//+------------------------------------------------------------------+
//|  SweepRB_EA.mq5                                                  |
//|  Session liquidity sweep + 5m Rejection Block (RB) entry         |
//|  HTF (15m) confluence filter: FVG / iFVG / Order Block / SMT     |
//|                                                                  |
//|  HOW IT WORKS                                                    |
//|  1. Builds a liquidity range (Asia preset: 09:30-20:00 NY,       |
//|     NY preset: London 02:00-05:00 NY).                           |
//|  2. In the entry window (Asia: 20:00-03:00 NY, NY: 09:45-12:00)  |
//|     it waits for a 5m candle that wicks beyond the range high/low|
//|     and CLOSES back inside = rejection block.                    |
//|  3. The RB wick must overlap a 15m FVG, iFVG or strong OB        |
//|     (or SMT divergence vs. a second symbol, if set).             |
//|  4. Places a limit order on the retrace into the wick, SL beyond |
//|     the wick, TP at fixed R or the opposite side of the range.   |
//|  5. 1% risk per trade, max 2 trades per session by default.      |
//|                                                                  |
//|  INSTALL (MT5 is free):                                          |
//|  File > Open Data Folder > MQL5 > Experts > paste this file.     |
//|  Open it in MetaEditor (F4) > Compile (F7). Then drag the EA     |
//|  onto any chart of the symbol and enable Algo Trading.           |
//|  Backtest: View > Strategy Tester, "Every tick based on real     |
//|  ticks". ALWAYS test on demo before a live / prop account.       |
//|                                                                  |
//|  IMPORTANT: set InpServerToNY correctly. Most brokers run at     |
//|  GMT+2 (winter) / GMT+3 (summer) = always 7h ahead of New York.  |
//|  Check: Market Watch time minus current NY time.                 |
//+------------------------------------------------------------------+
#property copyright "Mckaylan Monrose"
#property version   "1.00"
#property description "Liquidity sweep + 5m rejection block EA with 15m confluence"

#include <Trade\Trade.mqh>
CTrade trade;

enum SRB_PRESET { SRB_ASIA = 0,   // Asia: range 09:30-20:00, entries 20:00-03:00 NY
                  SRB_NY   = 1,   // NY: London range 02:00-05:00, entries 09:45-12:00 NY
                  SRB_CUSTOM = 2  // Custom times below
                };
enum SRB_TP     { SRB_TP_RR = 0,       // Fixed R multiple
                  SRB_TP_OPPOSITE = 1  // Opposite side of the range
                };

input group "=== Session (all times New York) ==="
input SRB_PRESET InpPreset      = SRB_ASIA;
input int        InpServerToNY  = 7;        // Broker server time minus NY time (hours)
input string     InpRangeStart  = "09:30";  // Custom: range start
input string     InpRangeEnd    = "20:00";  // Custom: range end
input string     InpEntryStart  = "20:00";  // Custom: entry window start
input string     InpEntryEnd    = "03:00";  // Custom: entry window end
input int        InpMaxTrades   = 2;        // Max trades per session

input group "=== Rejection block ==="
input ENUM_TIMEFRAMES InpEntryTF   = PERIOD_M5;
input double     InpMinWickPct     = 40;    // Min rejection wick, % of candle range
input double     InpEntryWickPct   = 0;     // Entry depth into wick (0 = body edge, 50 = mid-wick)
input int        InpPendingBars    = 6;     // Cancel unfilled limit after N entry-TF bars
input double     InpSLBufferPts    = 20;    // SL buffer beyond wick (points)
input double     InpMaxSLPts       = 0;     // Skip if SL wider than this (points, 0 = off)

input group "=== Higher-timeframe confluence (any one passes) ==="
input ENUM_TIMEFRAMES InpHTF       = PERIOD_M15;
input int        InpHTFLookback    = 96;    // HTF bars to scan (96 x 15m = 24h)
input bool       InpUseFVG         = true;  // Fair value gap
input bool       InpUseIFVG        = true;  // Inverse FVG
input bool       InpUseOB          = true;  // Strong order block
input double     InpOBDisplaceATR  = 1.0;   // OB: displacement body >= x * ATR(14)
input string     InpSMTSymbol      = "";    // SMT symbol, e.g. GBPUSD / US500 (empty = off)

input group "=== Risk & exits ==="
input double     InpRiskPct        = 1.0;   // Risk per trade (% of balance)
input SRB_TP     InpTPMode         = SRB_TP_RR;
input double     InpRR             = 2.0;   // Reward:risk when using fixed R
input bool       InpBreakEven      = true;  // Move SL to entry after X R
input double     InpBE_R           = 1.0;   // Break-even trigger (R)
input bool       InpFlattenAtEnd   = false; // Close open trades when entry window ends
input ulong      InpMagic          = 240501;

struct Session
{
   datetime rStart, rEnd, eStart, eEnd;   // server time
};

int      gRS, gRE, gES, gEE;   // minutes of NY day
datetime gLastBar = 0;
datetime gLastRB  = 0;

//+------------------------------------------------------------------+
int ParseHM(string s)
{
   string p[];
   if(StringSplit(s, ':', p) != 2) return -1;
   int h = (int)StringToInteger(p[0]);
   int m = (int)StringToInteger(p[1]);
   if(h < 0 || h > 23 || m < 0 || m > 59) return -1;
   return h * 60 + m;
}

datetime DayStart(datetime t) { return (datetime)((long)t - ((long)t % 86400)); }

int DurMin(int a, int b)
{
   int d = (b - a + 1440) % 1440;
   return d == 0 ? 1440 : d;
}

double NP(double p)
{
   double ts = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   if(ts <= 0) ts = _Point;
   return NormalizeDouble(MathRound(p / ts) * ts, _Digits);
}

//+------------------------------------------------------------------+
int OnInit()
{
   if(InpPreset == SRB_ASIA)      { gRS = 570; gRE = 1200; gES = 1200; gEE = 180; }
   else if(InpPreset == SRB_NY)   { gRS = 120; gRE = 300;  gES = 585;  gEE = 720; }
   else
   {
      gRS = ParseHM(InpRangeStart); gRE = ParseHM(InpRangeEnd);
      gES = ParseHM(InpEntryStart); gEE = ParseHM(InpEntryEnd);
      if(gRS < 0 || gRE < 0 || gES < 0 || gEE < 0)
      {
         Print("SweepRB: bad custom time, use HH:MM");
         return INIT_PARAMETERS_INCORRECT;
      }
   }
   if(StringLen(InpSMTSymbol) > 0 && !SymbolSelect(InpSMTSymbol, true))
      Print("SweepRB: SMT symbol not found: ", InpSMTSymbol);

   trade.SetExpertMagicNumber(InpMagic);
   trade.SetTypeFillingBySymbol(_Symbol);
   trade.SetDeviationInPoints(20);
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason) { ObjectsDeleteAll(0, "SRB_"); }

//+------------------------------------------------------------------+
//| Works out the most recent session; returns true if inside the    |
//| entry window right now.                                          |
//+------------------------------------------------------------------+
bool GetSession(datetime srv, Session &s)
{
   int off = InpServerToNY * 3600;
   datetime ny = srv - off;

   datetime es = DayStart(ny) + gES * 60;
   if(es > ny) es -= 86400;
   datetime ee = es + DurMin(gES, gEE) * 60;

   datetime re = DayStart(es) + gRE * 60;
   if(re > es) re -= 86400;
   datetime rs = re - DurMin(gRS, gRE) * 60;

   s.rStart = rs + off; s.rEnd = re + off;
   s.eStart = es + off; s.eEnd = ee + off;
   return ny < ee;
}

bool RangeHL(string sym, datetime from, datetime to, int minBars, double &hi, double &lo)
{
   MqlRates r[];
   int n = CopyRates(sym, InpEntryTF, from, to - 1, r);
   if(n < minBars || n <= 0) return false;
   hi = r[0].high; lo = r[0].low;
   for(int i = 1; i < n; i++) { hi = MathMax(hi, r[i].high); lo = MathMin(lo, r[i].low); }
   return true;
}

//+------------------------------------------------------------------+
bool IsOurs(string sym, long magic) { return sym == _Symbol && magic == (long)InpMagic; }

bool HasOurOrderOrPosition()
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong t = PositionGetTicket(i);
      if(t > 0 && IsOurs(PositionGetString(POSITION_SYMBOL), PositionGetInteger(POSITION_MAGIC))) return true;
   }
   for(int i = OrdersTotal() - 1; i >= 0; i--)
   {
      ulong t = OrderGetTicket(i);
      if(t > 0 && IsOurs(OrderGetString(ORDER_SYMBOL), OrderGetInteger(ORDER_MAGIC))) return true;
   }
   return false;
}

int TradesThisSession(const Session &s)
{
   int c = 0;
   if(!HistorySelect(s.eStart, TimeCurrent() + 60)) return 0;
   for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
   {
      ulong d = HistoryDealGetTicket(i);
      if(d == 0) continue;
      if(IsOurs(HistoryDealGetString(d, DEAL_SYMBOL), HistoryDealGetInteger(d, DEAL_MAGIC)) &&
         HistoryDealGetInteger(d, DEAL_ENTRY) == DEAL_ENTRY_IN) c++;
   }
   return c;
}

//+------------------------------------------------------------------+
void ManagePending(bool inWin)
{
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   for(int i = OrdersTotal() - 1; i >= 0; i--)
   {
      ulong t = OrderGetTicket(i);
      if(t == 0 || !IsOurs(OrderGetString(ORDER_SYMBOL), OrderGetInteger(ORDER_MAGIC))) continue;
      datetime setup = (datetime)OrderGetInteger(ORDER_TIME_SETUP);
      long type = OrderGetInteger(ORDER_TYPE);
      double tp = OrderGetDouble(ORDER_TP);

      bool kill = !inWin || (long)(TimeCurrent() - setup) >= (long)InpPendingBars * PeriodSeconds(InpEntryTF);
      if(type == ORDER_TYPE_SELL_LIMIT && tp > 0 && bid <= tp) kill = true;  // ran to target without us
      if(type == ORDER_TYPE_BUY_LIMIT  && tp > 0 && ask >= tp) kill = true;
      if(kill) trade.OrderDelete(t);
   }
}

void ManageOpen()
{
   if(!InpBreakEven) return;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong t = PositionGetTicket(i);
      if(t == 0 || !IsOurs(PositionGetString(POSITION_SYMBOL), PositionGetInteger(POSITION_MAGIC))) continue;
      long   type = PositionGetInteger(POSITION_TYPE);
      double op = PositionGetDouble(POSITION_PRICE_OPEN);
      double sl = PositionGetDouble(POSITION_SL);
      double tp = PositionGetDouble(POSITION_TP);
      if(type == POSITION_TYPE_BUY)
      {
         if(sl <= 0 || sl >= op) continue;
         if(SymbolInfoDouble(_Symbol, SYMBOL_BID) - op >= (op - sl) * InpBE_R) trade.PositionModify(t, NP(op), tp);
      }
      else
      {
         if(sl <= 0 || sl <= op) continue;
         if(op - SymbolInfoDouble(_Symbol, SYMBOL_ASK) >= (sl - op) * InpBE_R) trade.PositionModify(t, NP(op), tp);
      }
   }
}

void CloseAll()
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong t = PositionGetTicket(i);
      if(t > 0 && IsOurs(PositionGetString(POSITION_SYMBOL), PositionGetInteger(POSITION_MAGIC)))
         trade.PositionClose(t);
   }
}

//+------------------------------------------------------------------+
double LotsForRisk(double entry, double sl)
{
   double riskMoney = AccountInfoDouble(ACCOUNT_BALANCE) * InpRiskPct / 100.0;
   double tickVal  = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_VALUE);
   double tickSize = SymbolInfoDouble(_Symbol, SYMBOL_TRADE_TICK_SIZE);
   if(tickVal <= 0 || tickSize <= 0) return 0;
   double lossPerLot = MathAbs(entry - sl) / tickSize * tickVal;
   if(lossPerLot <= 0) return 0;
   double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double mn   = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double mx   = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   double lots = MathFloor((riskMoney / lossPerLot) / step) * step;
   if(lots < mn) return 0;          // can't size inside the risk limit -> skip
   return NormalizeDouble(MathMin(lots, mx), 2);
}

//+------------------------------------------------------------------+
//| HTF confluence                                                   |
//+------------------------------------------------------------------+
bool Overlap(double aLo, double aHi, double bLo, double bHi) { return aHi >= bLo && aLo <= bHi; }

bool SMT(bool isBuy, datetime rbTime, const Session &s)
{
   double oh, ol, wh, wl;
   if(!RangeHL(InpSMTSymbol, s.rStart, s.rEnd, 3, oh, ol)) return false;
   if(!RangeHL(InpSMTSymbol, s.rEnd, rbTime + PeriodSeconds(InpEntryTF), 1, wh, wl)) return false;
   return isBuy ? (wl >= ol) : (wh <= oh);   // other market failed to sweep
}

bool HTFZone(bool isBuy, double zLo, double zHi)
{
   MqlRates h[];
   ArraySetAsSeries(h, true);
   int n = CopyRates(_Symbol, InpHTF, 1, InpHTFLookback + 3, h);   // closed HTF bars, [0] = newest
   if(n < 20) return false;

   double atr = 0;
   for(int k = 0; k < 14; k++)
      atr += MathMax(h[k].high, h[k + 1].close) - MathMin(h[k].low, h[k + 1].close);
   atr /= 14.0;

   for(int i = 0; i <= n - 3; i++)
   {
      // --- FVG in trade direction
      if(InpUseFVG)
      {
         if(!isBuy && h[i].high < h[i + 2].low)        // bearish FVG
         {
            double lo = h[i].high, hi = h[i + 2].low; bool ok = true;
            for(int k = i - 1; k >= 0; k--) if(h[k].close > hi) { ok = false; break; }
            if(ok && Overlap(zLo, zHi, lo, hi)) return true;
         }
         if(isBuy && h[i].low > h[i + 2].high)         // bullish FVG
         {
            double lo = h[i + 2].high, hi = h[i].low; bool ok = true;
            for(int k = i - 1; k >= 0; k--) if(h[k].close < lo) { ok = false; break; }
            if(ok && Overlap(zLo, zHi, lo, hi)) return true;
         }
      }
      // --- Inverse FVG (opposite FVG that price closed through)
      if(InpUseIFVG)
      {
         if(!isBuy && h[i].low > h[i + 2].high)        // bullish FVG -> bearish iFVG
         {
            double lo = h[i + 2].high, hi = h[i].low; int inv = -1;
            for(int k = i - 1; k >= 0; k--) if(h[k].close < lo) { inv = k; break; }
            if(inv >= 0)
            {
               bool ok = true;
               for(int k = inv - 1; k >= 0; k--) if(h[k].close > hi) { ok = false; break; }
               if(ok && Overlap(zLo, zHi, lo, hi)) return true;
            }
         }
         if(isBuy && h[i].high < h[i + 2].low)         // bearish FVG -> bullish iFVG
         {
            double lo = h[i].high, hi = h[i + 2].low; int inv = -1;
            for(int k = i - 1; k >= 0; k--) if(h[k].close > hi) { inv = k; break; }
            if(inv >= 0)
            {
               bool ok = true;
               for(int k = inv - 1; k >= 0; k--) if(h[k].close < lo) { ok = false; break; }
               if(ok && Overlap(zLo, zHi, lo, hi)) return true;
            }
         }
      }
   }

   // --- Strong order block: last opposite candle before a displacement candle
   if(InpUseOB)
   {
      for(int j = 1; j < n; j++)
      {
         double body = MathAbs(h[j - 1].close - h[j - 1].open);
         if(body < InpOBDisplaceATR * atr) continue;
         if(!isBuy && h[j].close > h[j].open && h[j - 1].close < h[j - 1].open && h[j - 1].close < h[j].low)
         {
            double lo = h[j].low, hi = h[j].high; bool ok = true;
            for(int k = j - 2; k >= 0; k--) if(h[k].close > hi) { ok = false; break; }
            if(ok && Overlap(zLo, zHi, lo, hi)) return true;
         }
         if(isBuy && h[j].close < h[j].open && h[j - 1].close > h[j - 1].open && h[j - 1].close > h[j].high)
         {
            double lo = h[j].low, hi = h[j].high; bool ok = true;
            for(int k = j - 2; k >= 0; k--) if(h[k].close < lo) { ok = false; break; }
            if(ok && Overlap(zLo, zHi, lo, hi)) return true;
         }
      }
   }
   return false;
}

bool Confluence(bool isBuy, double zLo, double zHi, datetime rbTime, const Session &s)
{
   bool useSMT  = StringLen(InpSMTSymbol) > 0;
   bool useZone = InpUseFVG || InpUseIFVG || InpUseOB;
   if(!useSMT && !useZone) return true;              // filter switched off
   if(useSMT && SMT(isBuy, rbTime, s)) return true;
   if(useZone && HTFZone(isBuy, zLo, zHi)) return true;
   return false;
}

//+------------------------------------------------------------------+
void Place(bool isBuy, double entry, double sl, double rh, double rl)
{
   entry = NP(entry); sl = NP(sl);
   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double minDist = (double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) * _Point;

   // price already traded through the entry -> take it at market if still valid
   bool market = isBuy ? (entry >= ask - minDist) : (entry <= bid + minDist);
   double fill = market ? (isBuy ? ask : bid) : entry;
   if(isBuy ? fill <= sl : fill >= sl) return;

   double risk = MathAbs(fill - sl);
   if(InpMaxSLPts > 0 && risk / _Point > InpMaxSLPts) { Print("SweepRB: SL too wide, skipped"); return; }

   double tp = (InpTPMode == SRB_TP_RR) ? (isBuy ? fill + risk * InpRR : fill - risk * InpRR)
                                        : (isBuy ? rh : rl);
   tp = NP(tp);
   if(isBuy ? tp <= fill : tp >= fill) return;

   double lots = LotsForRisk(fill, sl);
   if(lots <= 0) { Print("SweepRB: lot size below broker minimum for this risk, skipped"); return; }

   string c = "SweepRB";
   bool ok;
   if(isBuy) ok = market ? trade.Buy(lots, _Symbol, 0, sl, tp, c)
                         : trade.BuyLimit(lots, entry, _Symbol, sl, tp, ORDER_TIME_GTC, 0, c);
   else      ok = market ? trade.Sell(lots, _Symbol, 0, sl, tp, c)
                         : trade.SellLimit(lots, entry, _Symbol, sl, tp, ORDER_TIME_GTC, 0, c);
   if(!ok) Print("SweepRB: order failed ", trade.ResultRetcode(), " ", trade.ResultRetcodeDescription());
}

void DrawRange(const Session &s, double rh, double rl)
{
   string a = "SRB_H_" + (string)(long)s.rStart, b = "SRB_L_" + (string)(long)s.rStart;
   if(ObjectFind(0, a) < 0)
   {
      ObjectCreate(0, a, OBJ_TREND, 0, s.rStart, rh, s.eEnd, rh);
      ObjectSetInteger(0, a, OBJPROP_COLOR, clrTomato);
      ObjectSetInteger(0, a, OBJPROP_RAY_RIGHT, false);
   }
   if(ObjectFind(0, b) < 0)
   {
      ObjectCreate(0, b, OBJ_TREND, 0, s.rStart, rl, s.eEnd, rl);
      ObjectSetInteger(0, b, OBJPROP_COLOR, clrDodgerBlue);
      ObjectSetInteger(0, b, OBJPROP_RAY_RIGHT, false);
   }
}

//+------------------------------------------------------------------+
void OnTick()
{
   Session s;
   bool inWin = GetSession(TimeCurrent(), s);

   ManagePending(inWin);
   ManageOpen();
   if(!inWin && InpFlattenAtEnd) CloseAll();

   datetime bt = iTime(_Symbol, InpEntryTF, 0);
   if(bt == 0 || bt == gLastBar) return;       // run once per new entry-TF bar
   gLastBar = bt;
   if(!inWin) return;

   if(HasOurOrderOrPosition()) return;
   if(TradesThisSession(s) >= InpMaxTrades) return;

   MqlRates b[];
   ArraySetAsSeries(b, true);
   if(CopyRates(_Symbol, InpEntryTF, 1, 1, b) != 1) return;   // last closed candle
   if(b[0].time < s.eStart || b[0].time == gLastRB) return;

   double rh, rl;
   if(!RangeHL(_Symbol, s.rStart, s.rEnd, 3, rh, rl)) return;
   DrawRange(s, rh, rl);

   double rng = b[0].high - b[0].low;
   if(rng <= 0) return;
   double bodyTop = MathMax(b[0].open, b[0].close);
   double bodyBot = MathMin(b[0].open, b[0].close);
   double spread  = SymbolInfoDouble(_Symbol, SYMBOL_ASK) - SymbolInfoDouble(_Symbol, SYMBOL_BID);

   // Bearish: swept range high, closed back inside
   if(b[0].high > rh && b[0].close < rh)
   {
      double wick = b[0].high - bodyTop;
      if(wick / rng * 100.0 >= InpMinWickPct && Confluence(false, bodyTop, b[0].high, b[0].time, s))
      {
         gLastRB = b[0].time;
         double entry = bodyTop + wick * InpEntryWickPct / 100.0;
         double sl    = b[0].high + InpSLBufferPts * _Point + spread;
         Place(false, entry, sl, rh, rl);
      }
   }
   // Bullish: swept range low, closed back inside
   else if(b[0].low < rl && b[0].close > rl)
   {
      double wick = bodyBot - b[0].low;
      if(wick / rng * 100.0 >= InpMinWickPct && Confluence(true, b[0].low, bodyBot, b[0].time, s))
      {
         gLastRB = b[0].time;
         double entry = bodyBot - wick * InpEntryWickPct / 100.0;
         double sl    = b[0].low - InpSLBufferPts * _Point;
         Place(true, entry, sl, rh, rl);
      }
   }
}
//+------------------------------------------------------------------+
