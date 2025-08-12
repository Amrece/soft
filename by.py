# ==============================================================================
# === UNIFIED SMART SNIPER BOT - v6.0.0 (SINGLE FILE - NO GECKO) ===
# ==============================================================================
#
#  🚀🔥 UNIFIED SINGLE-FILE FEATURES:
#  • Multi-Source Token Discovery: PumpPortal (pump.fun) + Raydium ONLY
#  • Real-time WebSocket Integration: فورية في اكتشاف العملات الجديدة
#  • Anti-MEV Sandwich Protection: تقليل الانزلاق السعري عند الشراء بشكل حاد
#  • Optimized Vigilance Mode: تحسين المراقبة المشددة لتجنب حظر الـ API
#  • 🛡️ Rug-Pull Protection - نظام حماية من سحب السيولة (v2.3 - الأكثر أماناً حتى الآن)
#  • 📊 Source Statistics: إحصائيات مفصلة لكل مصدر
#  • 🎯 Single File: جميع الوحدات في ملف واحد
#  • ❌ NO GeckoTerminal: تم إلغاء GeckoTerminal نهائياً
#
# ==============================================================================

import os
from collections import deque
import json
import base64
import logging
import requests
import asyncio
import time
import websockets
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import concurrent.futures
import threading


# --- Non-blocking HTTP helpers (wrap requests in threads to avoid blocking the event loop) ---
import asyncio

async def http_get(*args, **kwargs):
    return await asyncio.to_thread(requests.get, *args, **kwargs)

async def http_post(*args, **kwargs):
    return await asyncio.to_thread(requests.post, *args, **kwargs)
# --- مكونات Solana ---
from solana.rpc.async_api import AsyncClient
from solana.rpc.commitment import Commitment
from solana.rpc.types import TxOpts
from solders.keypair import Keypair
from solders.transaction import VersionedTransaction
from solders import message
from solders.pubkey import Pubkey
from spl.token.instructions import get_associated_token_address

# --- إعدادات التسجيل والبيئة ---
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("unified_sniper_v6_0_0.log"), logging.StreamHandler()]
)
load_dotenv()

# --- مفاتيح وإعدادات أساسية ---
private_key = os.getenv("PRIVATE_KEY")
if not private_key: raise ValueError("لم يتم تعيين PRIVATE_KEY في ملف .env")
wallet = Keypair.from_bytes(bytes.fromhex(private_key))

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
RPC_URL = os.getenv("RPC_URL")
if not RPC_URL: raise ValueError("لم يتم العثور على RPC_URL في ملف .env")

SOL_MINT_ADDRESS = "So11111111111111111111111111111111111111112"

# ==============================================================================
# ==== SMART CONFIGURATIONS ====
# ==============================================================================

TRADING_CONFIG = {
    'SIMULATION_MODE': True,
    'PRIORITY_FEE': 2_000_000,
    'BUY_SLIPPAGE_BPS': 250,  # <-- تخفيض حاد (2.5%) لمكافحة هجمات MEV
    'SELL_SLIPPAGE_BPS': 600,
    'PURCHASE_AMOUNT_USD': 40.0,
    'MINIMUM_BALANCE_SOL': 0.01,
    'MAX_ACTIVE_TRADES': 1,
    'SMART_BALANCE_CHECK': True,
    'SMART_TOKEN_SELECTION': True,
    'ENHANCED_CRITERIA': True,
    'REAL_TIME_PRICING': True,
    'MOMENTUM_ANALYSIS': True,
    'QUALITY_SCORING': True,
    'PREVENTION_SYSTEM': True,
    # === إعدادات المصادر الجديدة (بدون GeckoTerminal) ===
    'ENABLE_PUMPPORTAL': True,
    'ENABLE_RAYDIUM': True,
    'SOURCE_TIMEOUT_SECONDS': 10,
    'MULTI_SOURCE_LIMIT': 15,  # عدد العملات من جميع المصادر
    'PUMPPORTAL_WEIGHT': 0.7,  # 70% من العملات من PumpPortal
    'RAYDIUM_WEIGHT': 0.3,     # 30% من العملات من Raydium
}

SMART_CONFIG = {
    'MIN_LIQUIDITY': 8000,
    'EXCELLENT_LIQUIDITY': 25000,
    'MIN_BUYS_H1': 30,
    'EXCELLENT_BUYS_H1': 60,
    'MIN_SELLS_H1': 8,
    'MIN_BUY_TO_SELL_RATIO': 3.5,
    'EXCELLENT_BUY_SELL_RATIO': 6.0,
    'MIN_HOLDERS_COUNT': 20,
    'EXCELLENT_HOLDERS': 50,
    'MAX_TOP_HOLDER_PERCENTAGE': 0.35,
    'BLOCKED_ADDRESS_ENDINGS': ['fuck', 'bonk'],
    'MAX_ABSOLUTE_CONCENTRATION': 0.70,
    'MIN_AGE_MINUTES': 0.0,
    'MAX_AGE_MINUTES': 5.0,
    'OPTIMAL_AGE_MINUTES': 1.0,
    'MIN_MOMENTUM_SCORE': 80.0,
    'EXCELLENT_MOMENTUM': 92.0,
    'MIN_QUALITY_SCORE': 80.0,
    'EXCELLENT_QUALITY': 95.0,
    'CHECK_INTERVAL_SECONDS': 1,
    'ANALYSIS_TIMEOUT': 12,
    'PRICE_UPDATE_INTERVAL': 15,

    # نافذة الثواني الأولى التي نتجاوز فيها تحقق الحاملين/التركيز
    'SKIP_HOLDERS_FOR_FIRST_SECONDS': 90,
    # شراء تجريبي صغير ضمن النافذة (لتقليل المخاطرة)
    'PILOT_BUY_USD': 5.0,
    # خيار مستقبلي لزيادة المركز لاحقاً (غير مُستخدم هنا)
    'UPSCALE_TO_TARGET': False,

}

SMART_STRATEGY = {
    'EXCELLENT_HOLD': 120,
    'GOOD_HOLD': 90,
    'MODERATE_HOLD': 60,
    'MAX_HOLD': 150,
    'QUICK_PROFIT': 12.0,
    'FAST_PROFIT': 20.0,
    'TARGET_PROFIT': 30.0,
    'MEGA_PROFIT': 50.0,
    'SOFT_SL': -8.0,
    'NORMAL_SL': -12.0,
    'HARD_SL': -18.0,
    'EMERGENCY_SL': -25.0,
    'HYPER_VIGILANCE_INTERVAL_SECONDS': 2,
    'HYPER_VIGILANCE_DURATION_SECONDS': 90,
    'LIQUIDITY_CHECK_INTERVAL_FACTOR': 5,
    'EXCELLENT_CHECK_INTERVAL': 5,
    'GOOD_CHECK_INTERVAL': 7,
    'MODERATE_CHECK_INTERVAL': 10,
}

# ==============================================================================
# ==== PUMPPORTAL SOURCE (EMBEDDED) ====
# ==============================================================================

@dataclass
class PumpPortalToken:
    """بيانات العملة من PumpPortal"""
    mint: str
    name: str
    symbol: str
    description: str
    image: str
    created_timestamp: int
    raydium_pool: Optional[str] = None
    complete: bool = False
    total_supply: int = 0
    decimals: int = 6
    creator: str = ""
    market_cap: float = 0.0
    price_usd: float = 0.0
    liquidity_usd: float = 0.0
    volume_24h: float = 0.0
    
    def to_unified_format(self) -> Dict[str, Any]:
        """تحويل البيانات إلى تنسيق موحد"""
        return {
            'id': self.mint,
            'symbol': self.symbol,
            'name': self.name,
            'date_added': datetime.utcfromtimestamp(self.created_timestamp).isoformat() + 'Z',
            'age_minutes': (datetime.now(timezone.utc) - datetime.fromtimestamp(self.created_timestamp, timezone.utc)).total_seconds() / 60,
            'pool_address': self.raydium_pool or self.mint,
            'liquidity_usd': self.liquidity_usd,
            'buys': 0,  # سيتم تحديثها من بيانات التداول
            'sells': 0,  # سيتم تحديثها من بيانات التداول
            'market_cap_usd': self.market_cap,
            'price_usd': self.price_usd,
            'volume_24h': self.volume_24h,
            'creator': self.creator,
            'complete': self.complete,
            'source': 'pumpportal'
        }

class PumpPortalClient:
    """عميل PumpPortal للاتصال بـ WebSocket API"""
    
    def __init__(self):
        self.websocket_url = "wss://pumpportal.fun/api/data"
        self.connection = None
        self.new_tokens = deque(maxlen=1000)
        self.token_trades = {}
        self.is_connected = False
        
    async def connect(self):
        """الاتصال بـ WebSocket"""
        try:
            self.connection = await websockets.connect(self.websocket_url)
            self.is_connected = True
            logging.info("🔗 تم الاتصال بـ PumpPortal WebSocket")
            return True
        except Exception as e:
            logging.error(f"فشل الاتصال بـ PumpPortal: {e}")
            self.is_connected = False
            return False
    
    async def disconnect(self):
        """قطع الاتصال"""
        if self.connection:
            await self.connection.close()
            self.is_connected = False
            logging.info("🔌 تم قطع الاتصال من PumpPortal")
    
    async def subscribe_new_tokens(self):
        """الاشتراك في العملات الجديدة"""
        if not self.is_connected or not self.connection:
            return False
            
        try:
            payload = {"method": "subscribeNewToken"}
            await self.connection.send(json.dumps(payload))
            logging.info("📡 تم الاشتراك في العملات الجديدة من PumpPortal")
            return True
        except Exception as e:
            logging.error(f"فشل الاشتراك في العملات الجديدة: {e}")
            return False
    
    async def listen_for_messages(self):
        """الاستماع للرسائل الواردة"""
        if not self.is_connected or not self.connection:
            return
            
        try:
            async for message in self.connection:
                data = json.loads(message)
                await self._process_message(data)
        except websockets.exceptions.ConnectionClosed:
            logging.warning("⚠️ انقطع الاتصال مع PumpPortal")
            self.is_connected = False
        except Exception as e:
            logging.error(f"خطأ في استقبال الرسائل: {e}")
    
    async def _process_message(self, data: Dict[str, Any]):
        """معالجة الرسائل الواردة"""
        try:
            if 'mint' in data and 'name' in data:
                # رسالة عملة جديدة
                token = PumpPortalToken(
                    mint=data.get('mint', ''),
                    name=data.get('name', ''),
                    symbol=data.get('symbol', ''),
                    description=data.get('description', ''),
                    image=data.get('image', ''),
                    created_timestamp=data.get('created_timestamp', 0),
                    raydium_pool=data.get('raydium_pool'),
                    complete=data.get('complete', False),
                    total_supply=data.get('total_supply', 0),
                    decimals=data.get('decimals', 6),
                    creator=data.get('creator', ''),
                    market_cap=data.get('market_cap', 0.0),
                    price_usd=data.get('price_usd', 0.0)
                )
                
                self.new_tokens.append(token)
                logging.info(f"🆕 عملة جديدة من PumpPortal: {token.symbol} ({token.mint[:8]}...)")
                
            elif 'signature' in data and 'mint' in data:
                # رسالة تداول
                mint = data.get('mint')
                if mint not in self.token_trades:
                    self.token_trades[mint] = {'buys': 0, 'sells': 0, 'volume': 0.0}
                
                is_buy = data.get('is_buy', False)
                sol_amount = data.get('sol_amount', 0.0)
                
                if is_buy:
                    self.token_trades[mint]['buys'] += 1
                else:
                    self.token_trades[mint]['sells'] += 1
                
                self.token_trades[mint]['volume'] += sol_amount
                
        except Exception as e:
            logging.error(f"خطأ في معالجة رسالة PumpPortal: {e}")
    
    
    def get_new_tokens(self, limit: int = 10) -> List[Dict[str, Any]]:
            """الحصول على العملات الجديدة بتنسيق متوافق"""
            tokens = []
            count = min(limit, len(self.new_tokens))
            for _ in range(count):
                token = self.new_tokens.popleft()
                token_data = token.to_unified_format()
                if token.mint in self.token_trades:
                    trades = self.token_trades[token.mint]
                    token_data['buys'] = trades['buys']
                    token_data['sells'] = trades['sells']
                    token_data['volume_24h'] = trades['volume']
                tokens.append(token_data)
            return tokens

    async def run_forever(self):
        """حافظ على الاتصال مع PumpPortal مع إعادة اتصال تلقائية"""
        backoff = 1
        while True:
            try:
                if not self.is_connected:
                    ok = await self.connect()
                    if not ok:
                        await asyncio.sleep(backoff)
                        backoff = min(backoff * 2, 60)
                        continue
                    sub_ok = await self.subscribe_new_tokens()
                    if not sub_ok:
                        await asyncio.sleep(backoff)
                        backoff = min(backoff * 2, 60)
                        continue
                    backoff = 1
                await self.listen_for_messages()
            except Exception as e:
                logging.error(f"PumpPortal run_forever error: {e}")
            self.is_connected = False
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 60)

# ==============================================================================
# ==== RAYDIUM SOURCE (EMBEDDED) ====
# ==============================================================================

class RaydiumTokenSource:
    """مصدر العملات من Raydium API"""
    
    def __init__(self):
        self.base_url = "https://api-v3.raydium.io"
        self.last_request_time = 0
        self.rate_limit_delay = 1.0  # ثانية واحدة بين الطلبات
        self.processed_pools = set()
        
    async def _rate_limit(self):
        """تطبيق حد معدل الطلبات"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            await asyncio.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()
    
    async def get_new_pools(self, limit: int = 50) -> List[Dict[str, Any]]:
        """الحصول على المجمعات الجديدة من Raydium"""
        await self._rate_limit()
        
        try:
            url = f"{self.base_url}/pools/info/list"
            params = {
                "poolType": "all",
                "poolSortField": "default",  # الأحدث أولاً
                "sortType": "desc",
                "pageSize": limit,
                "page": 1
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and 'data' in data:
                    pools = data['data'].get('data', [])
                    return self._process_pools(pools)
                else:
                    logging.error(f"Raydium API error: {data.get('msg', 'Unknown error')}")
                    return []
            else:
                logging.error(f"Raydium API HTTP error: {response.status_code}")
                return []
                
        except Exception as e:
            logging.error(f"خطأ في جلب البيانات من Raydium: {e}")
            return []
    
    def _process_pools(self, pools: List[Dict]) -> List[Dict[str, Any]]:
        """معالجة بيانات المجمعات وتحويلها للتنسيق المطلوب"""
        processed_tokens = []
        
        for pool in pools:
            try:
                pool_id = pool.get('id', '')
                
                # تجنب المعالجة المكررة
                if pool_id in self.processed_pools:
                    continue
                
                self.processed_pools.add(pool_id)
                
                # استخراج معلومات العملة الأساسية (غير SOL)
                base_mint = pool.get('mintA', {})
                quote_mint = pool.get('mintB', {})
                
                # تحديد العملة الأساسية (ليست SOL)
                sol_address = "So11111111111111111111111111111111111111112"
                
                if base_mint.get('address') == sol_address:
                    token_mint = quote_mint
                elif quote_mint.get('address') == sol_address:
                    token_mint = base_mint
                else:
                    # إذا لم تكن إحدى العملات SOL، نأخذ الأولى
                    token_mint = base_mint
                
                if not token_mint.get('address'):
                    continue
                
                # حساب بيانات التداول
                volume_24h = float(pool.get('day', {}).get('volume', 0))
                fee_24h = float(pool.get('day', {}).get('feeA', 0)) + float(pool.get('day', {}).get('feeB', 0))
                
                # تقدير عدد المعاملات (تقريبي)
                avg_trade_size = 100  # متوسط حجم التداول بالدولار
                estimated_trades = int(volume_24h / avg_trade_size) if volume_24h > 0 else 0
                
                # توزيع تقريبي للشراء والبيع (70% شراء، 30% بيع للمجمعات الجديدة)
                buys = int(estimated_trades * 0.7)
                sells = int(estimated_trades * 0.3)
                
                token_data = {
                    'id': token_mint.get('address', ''),
                    'symbol': token_mint.get('symbol', 'UNKNOWN'),
                    'name': token_mint.get('name', 'Unknown Token'),
                    'date_added': datetime.utcnow().isoformat() + 'Z',  # Raydium لا يوفر تاريخ الإنشاء
                    'age_minutes': 0.0,
                    'pool_address': pool_id,
                    'liquidity_usd': float(pool.get('tvl', 0)),
                    'buys': buys,
                    'sells': sells,
                    'volume_24h': volume_24h,
                    'fee_24h': fee_24h,
                    'price_usd': float(token_mint.get('price', 0)),
                    'market_cap_usd': 0,  # غير متوفر مباشرة
                    'decimals': token_mint.get('decimals', 6),
                    'source': 'raydium',
                    'pool_type': pool.get('type', 'unknown'),
                    'apr_24h': float(pool.get('day', {}).get('apr', 0)),
                    'fee_rate': float(pool.get('feeRate', 0))
                }
                
                # فلترة العملات ذات السيولة المنخفضة جداً
                if token_data['liquidity_usd'] >= 1000:  # حد أدنى 1000 دولار سيولة
                    processed_tokens.append(token_data)
                    
            except Exception as e:
                logging.error(f"خطأ في معالجة مجمع Raydium: {e}")
                continue
        
        # ترتيب حسب السيولة (الأعلى أولاً)
        processed_tokens.sort(key=lambda x: x['liquidity_usd'], reverse=True)
        
        logging.info(f"🔄 تم معالجة {len(processed_tokens)} عملة جديدة من Raydium")
        return processed_tokens

# ==============================================================================
# ==== UNIFIED TOKEN SOURCE MANAGER ====
# ==============================================================================

class UnifiedTokenSourceManager:
    """مدير المصادر الموحد"""
    
    def __init__(self):
        self.pumpportal_client = PumpPortalClient() if TRADING_CONFIG['ENABLE_PUMPPORTAL'] else None
        self.raydium_source = RaydiumTokenSource() if TRADING_CONFIG['ENABLE_RAYDIUM'] else None
        self.processed_tokens = set()
        self.source_stats = {
            'pumpportal': {'success': 0, 'errors': 0, 'tokens': 0},
            'raydium': {'success': 0, 'errors': 0, 'tokens': 0}
        }
        self.background_task = None
        
    async def initialize(self):
        """تهيئة المصادر"""
        try:
            success = True
            
            # تهيئة PumpPortal
            if self.pumpportal_client:
                if await self.pumpportal_client.connect():
                    if await self.pumpportal_client.subscribe_new_tokens():
                        # بدء مهمة الاستماع في الخلفية
                        self.background_task = asyncio.create_task(self.pumpportal_client.run_forever())
                        logging.info("✅ تم تهيئة PumpPortal بنجاح")
                    else:
                        success = False
                else:
                    success = False
            
            # تهيئة Raydium (لا يحتاج تهيئة خاصة)
            if self.raydium_source:
                logging.info("✅ تم تهيئة Raydium بنجاح")
            
            logging.info("🔧 تم تهيئة مدير المصادر الموحد")
            return success
            
        except Exception as e:
            logging.error(f"خطأ في تهيئة مدير المصادر: {e}")
            return False
    
    async def shutdown(self):
        """إغلاق المصادر"""
        try:
            if self.background_task:
                self.background_task.cancel()
            
            if self.pumpportal_client:
                await self.pumpportal_client.disconnect()
                
            logging.info("🔌 تم إغلاق مدير المصادر الموحد")
        except Exception as e:
            logging.error(f"خطأ في إغلاق مدير المصادر: {e}")
    
    async def get_new_tokens(self, limit: int = 10) -> List[Dict[str, Any]]:
        """الحصول على العملات الجديدة من جميع المصادر"""
        all_tokens = []
        
        # حساب عدد العملات من كل مصدر
        pumpportal_limit = int(limit * TRADING_CONFIG['PUMPPORTAL_WEIGHT'])
        raydium_limit = int(limit * TRADING_CONFIG['RAYDIUM_WEIGHT'])
        
        # جلب العملات من PumpPortal
        if self.pumpportal_client and pumpportal_limit > 0:
            try:
                pumpportal_tokens = self.pumpportal_client.get_new_tokens(pumpportal_limit)
                all_tokens.extend(pumpportal_tokens)
                self.source_stats['pumpportal']['success'] += 1
                self.source_stats['pumpportal']['tokens'] += len(pumpportal_tokens)
            except Exception as e:
                logging.error(f"خطأ في جلب العملات من PumpPortal: {e}")
                self.source_stats['pumpportal']['errors'] += 1
        
        # جلب العملات من Raydium
        if self.raydium_source and raydium_limit > 0:
            try:
                raydium_tokens = await self.raydium_source.get_new_pools(raydium_limit)
                all_tokens.extend(raydium_tokens)
                self.source_stats['raydium']['success'] += 1
                self.source_stats['raydium']['tokens'] += len(raydium_tokens)
            except Exception as e:
                logging.error(f"خطأ في جلب العملات من Raydium: {e}")
                self.source_stats['raydium']['errors'] += 1
        
        # إزالة المكررات وفلترة العملات المعالجة مسبقاً
        unique_tokens = self._remove_duplicates_and_processed(all_tokens)
        
        # ترتيب العملات حسب الجودة والحداثة
        sorted_tokens = self._sort_tokens_by_quality(unique_tokens)
        
        logging.info(f"🔄 تم جلب {len(sorted_tokens)} عملة جديدة من المصادر")
        
        return sorted_tokens[:limit]
    
    def _remove_duplicates_and_processed(self, tokens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """إزالة المكررات والعملات المعالجة مسبقاً"""
        unique_tokens = []
        seen_addresses = set()
        
        for token in tokens:
            token_id = token.get('id', '')
            if token_id and token_id not in seen_addresses and token_id not in self.processed_tokens:
                seen_addresses.add(token_id)
                unique_tokens.append(token)
                self.processed_tokens.add(token_id)
        
        return unique_tokens
    
    def _sort_tokens_by_quality(self, tokens: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """ترتيب العملات حسب الجودة"""
        def quality_score(token):
            score = 0
            
            # نقاط حسب المصدر
            source_scores = {
                'pumpportal': 100,  # أعلى أولوية للعملات الجديدة
                'raydium': 80,      # أولوية متوسطة
            }
            score += source_scores.get(token.get('source', ''), 0)
            
            # نقاط حسب السيولة
            liquidity = token.get('liquidity_usd', 0)
            if liquidity >= 50000:
                score += 50
            elif liquidity >= 20000:
                score += 30
            elif liquidity >= 5000:
                score += 10
            
            # نقاط حسب النشاط
            buys = token.get('buys', 0)
            sells = token.get('sells', 0)
            if buys > 0 and sells > 0:
                ratio = buys / sells
                if ratio >= 3:
                    score += 30
                elif ratio >= 2:
                    score += 20
                elif ratio >= 1:
                    score += 10
            
            # نقاط حسب الحداثة
            try:
                date_added = token.get('date_added', '')
                if date_added:
                    token_time = datetime.fromisoformat(date_added.replace('Z', '+00:00'))
                    age_minutes = (datetime.now(timezone.utc) - token_time).total_seconds() / 60
                    if age_minutes <= 2:
                        score += 40  # عملة جديدة جداً
                    elif age_minutes <= 5:
                        score += 20
                    elif age_minutes <= 10:
                        score += 10
            except:
                pass
            
            return score
        
        return sorted(tokens, key=quality_score, reverse=True)
    
    def get_source_statistics(self) -> Dict[str, Any]:
        """الحصول على إحصائيات المصادر"""
        stats = {}
        for source, data in self.source_stats.items():
            success_rate = 0
            if data['success'] + data['errors'] > 0:
                success_rate = (data['success'] / (data['success'] + data['errors'])) * 100
            
            stats[source] = {
                'success_requests': data['success'],
                'error_requests': data['errors'],
                'success_rate': f"{success_rate:.1f}%",
                'total_tokens': data['tokens']
            }
        
        return stats

# ==============================================================================
# ==== SMART BALANCE CHECKER (UNCHANGED) ====
# ==============================================================================

class SmartBalanceChecker:
    def __init__(self):
        self.sol_price_cache = {
            'price': 180.0,
            'last_updated': datetime.fromtimestamp(0, timezone.utc),
            'cache_duration': 15
        }
        self.price_sources = [
            {'name': 'CoinGecko', 'url': 'https://api.coingecko.com/api/v3/simple/price?ids=solana&vs_currencies=usd', 'parser': lambda r: float(r.json()["solana"]["usd"])},
            {'name': 'Jupiter', 'url': 'https://price.jup.ag/v4/price?ids=SOL', 'parser': lambda r: float(r.json()["data"]["SOL"]["price"])}
        ]
    
    async def get_real_time_sol_price(self) -> float:
        cache_age = (datetime.now(timezone.utc) - self.sol_price_cache['last_updated']).total_seconds()
        if cache_age < self.sol_price_cache['cache_duration']:
            return self.sol_price_cache['price']
        for source in self.price_sources:
            try:
                response = requests.get(source['url'], timeout=3)
                if response.status_code == 200:
                    price = source['parser'](response)
                    self.sol_price_cache.update({'price': price, 'last_updated': datetime.now(timezone.utc)})
                    logging.info(f"💰 سعر SOL محدث: ${price:.2f}")
                    return price
            except Exception as e:
                logging.warning(f"فشل جلب السعر من {source['name']}: {e}")
                continue
        logging.warning(f"⚠️ استخدام آخر سعر معروف: ${self.sol_price_cache['price']:.2f}")
        return self.sol_price_cache['price']
    
    async def check_sufficient_balance(self, client, wallet, purchase_amount_usd: float) -> Tuple[bool, Dict]:
        if TRADING_CONFIG["SIMULATION_MODE"]:
            logging.info("✅ وضع المحاكاة مفعل، تخطي فحص الرصيد.")
            return True, {"sufficient": True, "amount": purchase_amount_usd, "sol_price": 0.0, "balance_sol": 999999.0, "required_sol": 0.0}
        try:
            sol_price = await self.get_real_time_sol_price()
            required_sol = purchase_amount_usd / sol_price
            fees_sol = 0.002
            total_needed_sol = required_sol + fees_sol
            
            balance_result = await client.get_balance(wallet.pubkey())
            current_balance_sol = balance_result.value / 10**9

            if current_balance_sol < TRADING_CONFIG['MINIMUM_BALANCE_SOL']:
                 logging.warning(f"❌ الرصيد ({current_balance_sol:.4f} SOL) أقل من الحد الأدنى المطلوب ({TRADING_CONFIG['MINIMUM_BALANCE_SOL']:.4f} SOL).")
                 return False, {'sufficient': False, 'reason': 'Minimum balance not met'}

            sufficient = current_balance_sol >= total_needed_sol
            
            if sufficient:
                logging.info(f"✅ الرصيد كافي: {current_balance_sol:.4f} SOL >= {total_needed_sol:.4f} SOL")
            else:
                max_possible = max((current_balance_sol - fees_sol) * sol_price * 0.98, 0)
                logging.warning(f"❌ الرصيد غير كافي للشراء بـ ${purchase_amount_usd:.2f}!")
                logging.warning(f"   المطلوب: {total_needed_sol:.4f} SOL | المتاح: {current_balance_sol:.4f} SOL")
                
                if max_possible >= 1.0:
                    suggested_amount = max_possible
                    logging.info(f"💡 اقتراح مبلغ بديل: ${suggested_amount:.2f}")
                    return True, {
                        'sufficient': True,
                        'original_amount': purchase_amount_usd,
                        'suggested_amount': suggested_amount,
                        'sol_price': sol_price,
                        'balance_sol': current_balance_sol
                    }
                else:
                    return False, {'sufficient': False, 'reason': 'Insufficient funds for purchase'}
            
            return sufficient, {
                'sufficient': sufficient,
                'amount': purchase_amount_usd,
                'sol_price': sol_price,
                'balance_sol': current_balance_sol,
                'required_sol': total_needed_sol
            }
            
        except Exception as e:
            logging.error(f"خطأ في فحص الرصيد الذكي: {e}")
            return False, {'error': str(e)}

# ==============================================================================
# ==== SMART TOKEN SELECTOR (UNCHANGED) ====
# ==============================================================================

class SmartTokenSelector:
    def __init__(self):
        self.selection_stats = {
            'total_analyzed': 0, 'selected': 0, 'rejected_momentum': 0, 
            'rejected_quality': 0, 'rejected_ratio': 0, 
            'rejected_concentration': 0, 'rejected_blocked_address': 0, 
            'avg_quality_score': 0.0
        }
    
    async def analyze_token_momentum(self, token_data: Dict) -> Dict:
        buys = token_data.get('buys', 0)
        sells = token_data.get('sells', 0)
        if sells == 0: buy_sell_ratio = float('inf') if buys > 0 else 0
        else: buy_sell_ratio = buys / sells
        if buy_sell_ratio >= 5.0: direction, momentum_score = 'strong_up', 95
        elif buy_sell_ratio >= 3.5: direction, momentum_score = 'moderate_up', 85
        elif buy_sell_ratio >= 2.0: direction, momentum_score = 'weak_up', 70
        elif buy_sell_ratio >= 1.0: direction, momentum_score = 'sideways', 50
        else: direction, momentum_score = 'down', 30
        total_activity = buys + sells
        if total_activity >= 50: momentum_score += 10
        elif total_activity >= 30: momentum_score += 5
        elif total_activity < 15: momentum_score -= 15
        age_minutes = -1.0
        try:
            date_added = token_data.get('date_added')
            if date_added:
                token_time = (datetime.fromisoformat(date_added[:-1]).replace(tzinfo=timezone.utc) if date_added.endswith('Z') else (datetime.fromisoformat(date_added) if '+' in date_added else datetime.fromisoformat(date_added).replace(tzinfo=timezone.utc)))
                age_minutes = (datetime.now(timezone.utc) - token_time).total_seconds() / 60
                if 0.5 <= age_minutes <= 1.5: momentum_score += 5
                elif age_minutes < 0.5: momentum_score -= 10
                elif age_minutes > 5: momentum_score -= 15
        except: pass
        momentum_score = max(0, min(100, momentum_score))
        return {'momentum_score': momentum_score, 'direction': direction, 'buy_sell_ratio': buy_sell_ratio, 'total_activity': total_activity, 'confidence_level': min(momentum_score + 10, 100), 'age_minutes': age_minutes}

    
    def calculate_quality_score(self, token_data: Dict, holders_count: int, concentration: float, momentum: Dict) -> Tuple[float, Dict]:
        score, details = 0, {}
        liquidity = token_data.get('liquidity_usd', 0)
        if liquidity >= SMART_CONFIG['EXCELLENT_LIQUIDITY']: liquidity_score = 100
        elif liquidity >= SMART_CONFIG['MIN_LIQUIDITY']: liquidity_score = 70 + ((liquidity - SMART_CONFIG['MIN_LIQUIDITY']) / (SMART_CONFIG['EXCELLENT_LIQUIDITY'] - SMART_CONFIG['MIN_LIQUIDITY'])) * 30
        else: liquidity_score = max(0, (liquidity / SMART_CONFIG['MIN_LIQUIDITY']) * 70)
        score += liquidity_score * 0.25; details['liquidity_score'] = liquidity_score
        buys = token_data.get('buys', 0)
        if buys >= SMART_CONFIG['EXCELLENT_BUYS_H1']: activity_score = 100
        elif buys >= SMART_CONFIG['MIN_BUYS_H1']: activity_score = 70 + ((buys - SMART_CONFIG['MIN_BUYS_H1']) / (SMART_CONFIG['EXCELLENT_BUYS_H1'] - SMART_CONFIG['MIN_BUYS_H1'])) * 30
        else: activity_score = max(0, (buys / SMART_CONFIG['MIN_BUYS_H1']) * 70)
        score += activity_score * 0.25; details['activity_score'] = activity_score
        ratio = momentum['buy_sell_ratio']
        if ratio >= SMART_CONFIG['EXCELLENT_BUY_SELL_RATIO']: ratio_score = 100
        elif ratio >= SMART_CONFIG['MIN_BUY_TO_SELL_RATIO']: ratio_score = 70 + ((ratio - SMART_CONFIG['MIN_BUY_TO_SELL_RATIO']) / (SMART_CONFIG['EXCELLENT_BUY_SELL_RATIO'] - SMART_CONFIG['MIN_BUY_TO_SELL_RATIO'])) * 30
        else: ratio_score = max(0, (ratio / SMART_CONFIG['MIN_BUY_TO_SELL_RATIO']) * 70)
        score += ratio_score * 0.20; details['ratio_score'] = ratio_score
        momentum_score = momentum['momentum_score']
        score += momentum_score * 0.20; details['momentum_score'] = momentum_score
        if holders_count is not None and concentration is not None:
            if holders_count >= SMART_CONFIG['EXCELLENT_HOLDERS'] and concentration <= SMART_CONFIG['MAX_TOP_HOLDER_PERCENTAGE']: holders_score = 100
            elif holders_count >= SMART_CONFIG['MIN_HOLDERS_COUNT'] and concentration <= SMART_CONFIG['MAX_TOP_HOLDER_PERCENTAGE']: holders_score = 80
            elif holders_count >= SMART_CONFIG['MIN_HOLDERS_COUNT']: holders_score = 60
            else: holders_score = 30
        else: holders_score = 50
        score += holders_score * 0.10; details['holders_score'] = holders_score
        return min(100, max(0, score)), details
    
    def should_select_token(self, token_data: Dict, quality_score: float, momentum: Dict) -> Tuple[bool, str]:
        token_address = token_data.get('id', '')
        for ending in SMART_CONFIG['BLOCKED_ADDRESS_ENDINGS']:
            if token_address.endswith(ending):
                return False, f"عنوان محظور: ينتهي بـ '{ending}'"

        concentration = token_data.get('concentration')
        if concentration is not None and concentration > SMART_CONFIG['MAX_ABSOLUTE_CONCENTRATION']:
            return False, f"تركيز خطير: {concentration:.1%}"

        age_minutes = momentum.get('age_minutes', -1.0)
        min_age, max_age = SMART_CONFIG['MIN_AGE_MINUTES'], SMART_CONFIG['MAX_AGE_MINUTES']
        if not (min_age <= age_minutes <= max_age):
            return False, f"عمر غير مناسب: {age_minutes:.1f} دقيقة"

        if quality_score < SMART_CONFIG['MIN_QUALITY_SCORE']:
            return False, f"جودة منخفضة: {quality_score:.1f}"
        
        if momentum['direction'] not in ['strong_up', 'moderate_up']:
            return False, f"زخم غير صاعد: {momentum['direction']}"
        
        if momentum['buy_sell_ratio'] < SMART_CONFIG['MIN_BUY_TO_SELL_RATIO']:
            return False, f"نسبة ضعيفة: {momentum['buy_sell_ratio']:.1f}"
        
        if momentum['total_activity'] < 25:
            return False, f"نشاط منخفض: {momentum['total_activity']}"
        
        symbol = token_data.get('symbol', 'UNKNOWN')
        name, symbol_lower = token_data.get('name', '').lower(), symbol.lower()
        suspicious_patterns = ['test', 'copy', 'fake', 'scam', 'rug', 'honey', 'trap', 'pump', 'dump', 'moon', 'rocket', 'gem', 'diamond', 'x100', 'x1000', '100x', '1000x', 'coin', 'token', 'lol', 'wtf', 'omg', '!!!', '???', 'free', 'bonus', 'Pump']
        for pattern in suspicious_patterns:
            if pattern in name or pattern in symbol_lower:
                return False, f"اسم مشبوه: {pattern}"
        
        quality_level = "ممتاز" if quality_score >= 95 else "جيد"
        return True, f"مختار - {quality_level} (جودة: {quality_score:.1f}, زخم: {momentum['momentum_score']:.1f})"
    
    def update_stats(self, selected: bool, reason: str, quality_score: float):
        self.selection_stats['total_analyzed'] += 1
        
        if selected:
            self.selection_stats['selected'] += 1
        elif 'عنوان محظور' in reason:
            self.selection_stats['rejected_blocked_address'] += 1
        elif 'تركيز' in reason:
            self.selection_stats['rejected_concentration'] += 1
        elif 'زخم' in reason or 'اتجاه' in reason:
            self.selection_stats['rejected_momentum'] += 1
        elif 'جودة' in reason:
            self.selection_stats['rejected_quality'] += 1
        elif 'نسبة' in reason:
            self.selection_stats['rejected_ratio'] += 1
        
        total, current_avg = self.selection_stats['total_analyzed'], self.selection_stats['avg_quality_score']
        self.selection_stats['avg_quality_score'] = ((current_avg * (total - 1)) + quality_score) / total

# ==============================================================================
# ==== SMART TRADE & MONITOR (UNCHANGED) ====
# ==============================================================================

@dataclass
class SmartTrade:
    token_address: str
    pool_address: str
    symbol: str
    purchase_price: float
    purchase_time: datetime
    quality_score: float
    momentum_score: float
    direction: str
    buy_sell_ratio: float
    max_hold_time: int
    analysis_time: float
    initial_liquidity_usd: float
    initial_concentration: float
    highest_price: float = 0.0
    lowest_price: float = float('inf')
    price_checks: int = 0
    last_check_time: datetime = None

class SmartMonitor:
    def __init__(self):
        self.active_trades: Dict[str, SmartTrade] = {}
        
    def add_smart_trade(self, token_address: str, pool_address: str, symbol: str, purchase_price: float,
                       quality_score: float, momentum_score: float, direction: str,
                       buy_sell_ratio: float, analysis_time: float, 
                       initial_liquidity_usd: float, initial_concentration: float):
        if quality_score >= 95: max_hold_time = SMART_STRATEGY['EXCELLENT_HOLD']
        elif quality_score >= 85: max_hold_time = SMART_STRATEGY['GOOD_HOLD']
        else: max_hold_time = SMART_STRATEGY['MODERATE_HOLD']
        
        self.active_trades[token_address] = SmartTrade(
            token_address=token_address, pool_address=pool_address, symbol=symbol,
            purchase_price=purchase_price, purchase_time=datetime.now(timezone.utc),
            quality_score=quality_score, momentum_score=momentum_score,
            direction=direction, buy_sell_ratio=buy_sell_ratio,
            max_hold_time=max_hold_time, analysis_time=analysis_time,
            initial_liquidity_usd=initial_liquidity_usd, initial_concentration=initial_concentration,
            highest_price=purchase_price, lowest_price=purchase_price,
            last_check_time=datetime.now(timezone.utc)
        )
        logging.info(f"🎯 بدء قنص ذكي {symbol} - جودة: {quality_score:.1f}, زخم: {momentum_score:.1f} {token_address}")
    
    def get_smart_decision(self, trade: SmartTrade, current_price: float, time_held: int) -> Tuple[str, str]:
        profit_percentage = ((current_price - trade.purchase_price) / trade.purchase_price) * 100
        trade.highest_price = max(trade.highest_price, current_price)
        trade.lowest_price = min(trade.lowest_price, current_price)
        if profit_percentage >= SMART_STRATEGY['MEGA_PROFIT']: return "SELL", f"Mega Profit ({profit_percentage:.1f}%)"
        if trade.quality_score >= 95:
            if profit_percentage >= SMART_STRATEGY['TARGET_PROFIT'] and time_held >= 60: return "SELL", f"Excellent Target ({profit_percentage:.1f}%)"
            elif profit_percentage >= SMART_STRATEGY['FAST_PROFIT'] and time_held >= 45: return "SELL", f"Excellent Fast ({profit_percentage:.1f}%)"
            elif profit_percentage <= SMART_STRATEGY['NORMAL_SL']: return "SELL", f"Excellent SL ({profit_percentage:.1f}%)"
        elif trade.quality_score >= 85:
            if profit_percentage >= SMART_STRATEGY['FAST_PROFIT'] and time_held >= 30: return "SELL", f"Good Fast ({profit_percentage:.1f}%)"
            elif profit_percentage >= SMART_STRATEGY['QUICK_PROFIT'] and time_held >= 40: return "SELL", f"Good Quick ({profit_percentage:.1f}%)"
            elif profit_percentage <= SMART_STRATEGY['NORMAL_SL']: return "SELL", f"Good SL ({profit_percentage:.1f}%)"
        else:
            if profit_percentage >= SMART_STRATEGY['QUICK_PROFIT'] and time_held >= 20: return "SELL", f"Moderate Quick ({profit_percentage:.1f}%)"
            elif profit_percentage <= SMART_STRATEGY['SOFT_SL']: return "SELL", f"Moderate Soft SL ({profit_percentage:.1f}%)"
        if trade.highest_price > trade.purchase_price:
            drop_from_high = ((current_price - trade.highest_price) / trade.highest_price) * 100
            trailing_threshold = -10.0 if trade.quality_score >= 90 else -8.0
            if drop_from_high <= trailing_threshold and profit_percentage > 3.0: return "SELL", f"Smart Trailing ({profit_percentage:.1f}%)"
        if time_held >= trade.max_hold_time: return "SELL", f"Smart Max Hold ({profit_percentage:.1f}%)"
        return "HOLD", f"Smart Monitoring ({profit_percentage:.1f}%)"

class SmartBotState:
    def __init__(self):
        self.balance_checker = SmartBalanceChecker()
        self.token_selector = SmartTokenSelector()
        self.monitor = SmartMonitor()
        self.processed_tokens = set()
        self.stats = {'session_start': datetime.now(timezone.utc), 'tokens_analyzed': 0, 'tokens_sniped': 0, 'successful_snipes': 0, 'failed_snipes': 0, 'prevented_failures': 0, 'total_profit_loss': 0.0, 'avg_analysis_time': 0.0, 'avg_quality_score': 0.0}

# ==============================================================================
# ==== HELPER FUNCTIONS (UNCHANGED) ====
# ==============================================================================

async def send_telegram_message(message_text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID: return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message_text, "parse_mode": "HTML", "disable_web_page_preview": True}
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        logging.error(f"خطأ في إرسال رسالة Telegram: {e}")

async def get_token_decimals(client: AsyncClient, token_address_str: str):
    try:
        token_pubkey = Pubkey.from_string(token_address_str)
        supply_resp = await client.get_token_supply(token_pubkey)
        return supply_resp.value.decimals
    except Exception:
        return 6

async def get_token_supply_and_holders(client: AsyncClient, token_address_str: str, *, silent: bool = False):
    try:
        token_pubkey = Pubkey.from_string(token_address_str)
        supply_resp = await client.get_token_supply(token_pubkey)
        decimals = supply_resp.value.decimals
        total_supply_ui = supply_resp.value.ui_amount
        if not total_supply_ui or total_supply_ui == 0: return 0, 0.0
        largest_accounts_resp = await client.get_token_largest_accounts(token_pubkey, commitment="confirmed")
        largest_accounts = largest_accounts_resp.value
        holders_count = len(largest_accounts)
        top_10_supply_raw = sum(int(acc.amount.amount) for acc in largest_accounts)
        top_10_supply_ui = top_10_supply_raw / (10**decimals)
        concentration_ratio = top_10_supply_ui / total_supply_ui
        return holders_count, concentration_ratio
    except Exception as e:
        logging.debug(f"⚪️ (تجاهل مؤقت) فشل التحقق من الحاملين لـ {token_address_str}: {e}") if silent else logging.warning(f"فشل التحقق من الحاملين لـ {token_address_str}: {e}")
        return None, None

async def get_quote(input_mint, output_mint, amount, slippage_bps):
    try:
        url = f"https://quote-api.jup.ag/v6/quote?inputMint={input_mint}&outputMint={output_mint}&amount={amount}&slippageBps={slippage_bps}"
        response = requests.get(url, timeout=8)
        if not response.ok: return None
        return response.json()
    except Exception as e:
        logging.error(f"خطأ في get_quote: {e}")
        return None
        
async def get_swap_transaction(quote_data, user_pubkey, priority_fee):
    try:
        payload = {
            "quoteResponse": quote_data, "userPublicKey": str(user_pubkey),
            "wrapAndUnwrapSol": True, "dynamicComputeUnitLimit": True,
            "prioritizationFeeLamports": priority_fee
        }
        response = requests.post("https://quote-api.jup.ag/v6/swap", json=payload, timeout=8)
        if not response.ok:
            logging.error(f"فشل الحصول على معاملة تبادل من Jupiter: {response.text}")
            return None
        return response.json().get("swapTransaction")
    except Exception as e:
        logging.error(f"خطأ في إنشاء معاملة التبادل: {e}")
        return None

async def execute_transaction(client, swap_transaction, transaction_type):
    if not swap_transaction: return None, None
    try:
        tx_bytes = base64.b64decode(swap_transaction)
        tx = VersionedTransaction.from_bytes(tx_bytes)
        signature = wallet.sign_message(message.to_bytes_versioned(tx.message))
        signed_tx = VersionedTransaction.populate(tx.message, [signature])
        opts = TxOpts(skip_preflight=False, preflight_commitment="confirmed")
        attempts = 0

        while True:

            try:

                result = await client.send_raw_transaction(bytes(signed_tx), opts=opts)

                break

            except Exception as e:

                attempts += 1

                if attempts >= 3:

                    raise

                await asyncio.sleep(0.25 * attempts)
        return signed_tx, result.value
    except Exception as e:
        logging.error(f"[{transaction_type}] خطأ في تنفيذ المعاملة: {e}")
        return None, None

async def get_token_balance(client, token_address):
    try:
        ata = get_associated_token_address(wallet.pubkey(), Pubkey.from_string(token_address))
        balance_result = await client.get_token_account_balance(ata)
        return int(balance_result.value.amount)
    except Exception: return 0

# ==============================================================================
# ==== SMART SNIPE & SELL FUNCTIONS (UNCHANGED) ====
# ==============================================================================

async def smart_snipe_token(client, token, purchase_amount_usd, quality_score, momentum, analysis_time, initial_concentration):
    token_address, symbol = token['id'], token['symbol']
    mode_log = "[محاكاة ذكية]" if TRADING_CONFIG['SIMULATION_MODE'] else "[قنص ذكي]"
    start_time = time.time()
    logging.info(f"--- {mode_log} بدء قنص ذكي {symbol} ---")
    try:
        sol_price = await smart_bot_state.balance_checker.get_real_time_sol_price()
        # اختيار قيمة الشراء الفعلية وفق نافذة السرعة
        skip_window = SMART_CONFIG.get('SKIP_HOLDERS_FOR_FIRST_SECONDS', 0)
        pilot_usd = SMART_CONFIG.get('PILOT_BUY_USD', TRADING_CONFIG['PURCHASE_AMOUNT_USD'])
        age_sec = momentum.get('age_minutes', -1) * 60 if momentum.get('age_minutes', -1) >= 0 else 9999
        effective_usd = pilot_usd if age_sec < skip_window else purchase_amount_usd
        lamports_to_spend = int((purchase_amount_usd / sol_price) * 10**9)
        buy_quote = await get_quote(SOL_MINT_ADDRESS, token_address, str(lamports_to_spend), TRADING_CONFIG['BUY_SLIPPAGE_BPS'])
        if not buy_quote: raise Exception("فشل الحصول على عرض سعر للقنص الذكي")
        
        token_decimals = await get_token_decimals(client, token_address)
        tokens_received = int(buy_quote.get("outAmount", 0)) / (10 ** token_decimals)
        purchase_price = purchase_amount_usd / tokens_received if tokens_received > 0 else 0
        
        if TRADING_CONFIG['SIMULATION_MODE']:
            logging.info(f"✅ {mode_log} تم تأكيد القنص الذكي. السعر: ${purchase_price:.8f}")
            logging.info(f"   جودة: {quality_score:.1f} | زخم: {momentum['momentum_score']:.1f} | تحليل: {analysis_time:.1f}s")
            await send_telegram_message(f"🧠 {mode_log} قنص ذكي {symbol}\nالجودة: {quality_score:.1f}/100\nالزخم: {momentum['momentum_score']:.1f} ({momentum['direction']})\nنسبة الشراء/البيع: {momentum['buy_sell_ratio']:.1f}\nالمبلغ: ${purchase_amount_usd:.2f}\nوقت التحليل: {analysis_time:.1f}s\nالمصدر: {token.get('source', 'unknown')}")
            smart_bot_state.stats['tokens_sniped'] += 1
            return "SIMULATION_SMART_SUCCESS", purchase_price, quality_score, momentum, analysis_time, initial_concentration

        swap_tx_encoded = await get_swap_transaction(buy_quote, wallet.pubkey(), TRADING_CONFIG['PRIORITY_FEE'])
        signed_tx, tx_hash = await execute_transaction(client, swap_tx_encoded, "Smart Snipe")
        
        if not signed_tx or not tx_hash: raise Exception("فشل إرسال معاملة القنص الذكي")
        
        logging.info(f"⏳ انتظار تأكيد قنص ذكي {tx_hash}...")
        recent_blockhash_data = await client.get_latest_blockhash()
        await client.confirm_transaction(tx_hash, commitment="confirmed", last_valid_block_height=recent_blockhash_data.value.last_valid_block_height)
        
        await send_telegram_message(f"🧠 {mode_log} تم قنص ذكي {symbol} بنجاح!\nالجودة: {quality_score:.1f}/100\nالزخم: {momentum['momentum_score']:.1f} ({momentum['direction']})\nنسبة الشراء/البيع: {momentum['buy_sell_ratio']:.1f}\nالمصدر: {token.get('source', 'unknown')}\n<a href='https://solscan.io/tx/{tx_hash}'>عرض على Solscan</a>")
        await asyncio.sleep(1)
        
        if await get_token_balance(client, token_address) > 0:
            execution_time = time.time() - start_time
            logging.info(f"✅ [قنص ذكي] تم تأكيد القنص الذكي. وقت التنفيذ: {execution_time:.2f}s")
            smart_bot_state.stats['tokens_sniped'] += 1
            return str(tx_hash), purchase_price, quality_score, momentum, analysis_time, initial_concentration
        else:
            raise Exception("لم يتم العثور على رصيد بعد تأكيد القنص الذكي!")
            
    except Exception as e:
        logging.error(f"فشل قنص ذكي {symbol}: {e}")
        await send_telegram_message(f"❌ {mode_log} فشل قنص ذكي {symbol}: {e}")
        return None, None, None, None, None, None

async def smart_sell_token(client, token_addr, sell_reason, trade: SmartTrade, purchase_time=None, emergency: bool = False):
    mode_log = "[محاكاة ذكية]" if TRADING_CONFIG['SIMULATION_MODE'] else "[بيع ذكي]"
    hold_time_seconds = 0
    if purchase_time: hold_time_seconds = (datetime.now(timezone.utc) - purchase_time).total_seconds()
    
    if TRADING_CONFIG['SIMULATION_MODE']:
        try:
            profit_loss_percent_str = "0"
            if '(' in sell_reason and '%' in sell_reason: profit_loss_percent_str = sell_reason.split('(')[-1].replace('%)', '').replace('N/A', '0')
            profit_loss_percent_simulated = float(profit_loss_percent_str) / 100
            sell_value_usd = TRADING_CONFIG['PURCHASE_AMOUNT_USD'] * (1 + profit_loss_percent_simulated)
            profit_loss_usd = sell_value_usd - TRADING_CONFIG['PURCHASE_AMOUNT_USD']
            profit_emoji = "🚀" if profit_loss_usd > 0 else "📉"
            if profit_loss_usd > 0: smart_bot_state.stats['successful_snipes'] += 1
            else: smart_bot_state.stats['failed_snipes'] += 1
            smart_bot_state.stats['total_profit_loss'] += profit_loss_usd
            message = (f"💰 {mode_log} تم بيع ذكي {trade.symbol}!\nالجودة: {trade.quality_score:.1f}/100\nالزخم: {trade.momentum_score:.1f} ({trade.direction})\nالسبب: {sell_reason}\nالربح/الخسارة: {profit_emoji} ${profit_loss_usd:.2f} ({profit_loss_percent_simulated:.2%})\nوقت القنص: {hold_time_seconds:.0f}s\nتحليل: {trade.analysis_time:.1f}s | فحوصات: {trade.price_checks}")
            await send_telegram_message(message)
            logging.info(message)
            return True
        except Exception as e:
            logging.error(f"فشل محاكاة بيع القنص الذكي: {e}")
            return False

    token_balance = await get_token_balance(client, token_addr)
    if token_balance <= 0:
        logging.warning(f"لا يوجد رصيد لـ {trade.symbol} للبيع.")
        return False
    
    try:
        sell_quote = await get_quote(token_addr, SOL_MINT_ADDRESS, str(token_balance), TRADING_CONFIG['SELL_SLIPPAGE_BPS'])
        if not sell_quote or float(sell_quote.get("outAmount", 0)) == 0:
            logging.warning(f"⚠️ لا توجد سيولة كافية أو سعر لـ {token_addr} للبيع.")
            return False

        priority_fee = TRADING_CONFIG['PRIORITY_FEE'] * 5 if emergency else TRADING_CONFIG['PRIORITY_FEE']
        if emergency:
            logging.warning(f"⚡️ تفعيل وضع البيع الطارئ لـ {trade.symbol} برسوم معززة: {priority_fee}")
        
        swap_tx_encoded = await get_swap_transaction(sell_quote, wallet.pubkey(), priority_fee)
        signed_tx, tx_hash = await execute_transaction(client, swap_tx_encoded, "Smart Sell")
        
        if signed_tx and tx_hash:
            logging.info(f"⏳ انتظار تأكيد بيع {trade.symbol} ({tx_hash})...")
            recent_blockhash_data = await client.get_latest_blockhash()
            await client.confirm_transaction(tx_hash, commitment="confirmed", last_valid_block_height=recent_blockhash_data.value.last_valid_block_height)
            
            sol_price = await smart_bot_state.balance_checker.get_real_time_sol_price()
            sol_received = int(sell_quote.get("outAmount", 0)) / 10**9
            sell_value_usd = sol_received * sol_price
            profit_loss_usd = sell_value_usd - TRADING_CONFIG['PURCHASE_AMOUNT_USD']
            profit_loss_percent = (profit_loss_usd / TRADING_CONFIG['PURCHASE_AMOUNT_USD']) * 100 if TRADING_CONFIG['PURCHASE_AMOUNT_USD'] > 0 else 0
            profit_emoji = "🚀" if profit_loss_usd > 0 else "📉"
            
            if profit_loss_usd > 0: smart_bot_state.stats['successful_snipes'] += 1
            else: smart_bot_state.stats['failed_snipes'] += 1
            smart_bot_state.stats['total_profit_loss'] += profit_loss_usd
            
            message = (f"💰 {mode_log} تم بيع ذكي {trade.symbol}!\nالجودة: {trade.quality_score:.1f}/100\nالزخم: {trade.momentum_score:.1f} ({trade.direction})\nالسبب: {sell_reason}\nالربح/الخسارة: {profit_emoji} ${profit_loss_usd:.2f} ({profit_loss_percent:.2f}%)\nوقت القنص: {hold_time_seconds:.0f}s\n<a href='https://solscan.io/tx/{tx_hash}'>عرض على Solscan</a>")
            await send_telegram_message(message)
            return True
        
        return None
        
    except Exception as e:
        logging.error(f"فشل بيع ذكي لـ {token_addr}: {e}")
        return False

# ==============================================================================
# ==== MONITOR SMART TRADES (UNCHANGED) ====
# ==============================================================================

async def monitor_smart_trades(client):
    if not smart_bot_state.monitor.active_trades: return
    current_time_utc = datetime.now(timezone.utc)
    tokens_to_remove = []
    
    for token_addr, trade in list(smart_bot_state.monitor.active_trades.items()):
        current_liquidity_usd = None
        current_concentration = None
        
        try:
            time_held_seconds = (current_time_utc - trade.purchase_time).total_seconds()

            if time_held_seconds < SMART_STRATEGY['HYPER_VIGILANCE_DURATION_SECONDS']:
                check_interval = SMART_STRATEGY['HYPER_VIGILANCE_INTERVAL_SECONDS']
            else:
                if trade.quality_score >= 95: check_interval = SMART_STRATEGY['EXCELLENT_CHECK_INTERVAL']
                elif trade.quality_score >= 85: check_interval = SMART_STRATEGY['GOOD_CHECK_INTERVAL']
                else: check_interval = SMART_STRATEGY['MODERATE_CHECK_INTERVAL']
            
            if (trade.last_check_time and (current_time_utc - trade.last_check_time).total_seconds() < check_interval):
                continue
            
            # =================================================================
            # ==== 🛡️ نظام الحماية من سحب السيولة (v2.3) 🛡️ ====
            # =================================================================
            try:
                # فحص التركيز في كل دورة
                _, current_concentration = await get_token_supply_and_holders(client, token_addr)
                if current_concentration:
                    if current_concentration > SMART_CONFIG['MAX_ABSOLUTE_CONCENTRATION']:
                        reason = f"🚨 بيع طارئ: تركيز خطير {current_concentration:.1%}"
                        logging.warning(f"{reason} للعملة {trade.symbol}")
                        if await smart_sell_token(client, token_addr, reason, trade, trade.purchase_time, emergency=True) is not None:
                            tokens_to_remove.append(token_addr)
                            continue

                    if trade.initial_concentration and current_concentration > (trade.initial_concentration + 0.09):
                        reason = f"🚨 بيع أمني: تركيز الحاملين ارتفع إلى {current_concentration:.1%}"
                        logging.warning(f"{reason} للعملة {trade.symbol}")
                        if await smart_sell_token(client, token_addr, reason, trade, trade.purchase_time, emergency=True) is not None:
                            tokens_to_remove.append(token_addr)
                            continue
                        
            except Exception as security_e:
                logging.error(f"خطأ في نظام الحماية الأمني لـ {trade.symbol}: {security_e}")
            # =================================================================
            
            sol_price = await smart_bot_state.balance_checker.get_real_time_sol_price()
            current_price = None
            try:
                decimals = await get_token_decimals(client, token_addr)
                quote = await get_quote(token_addr, SOL_MINT_ADDRESS, str(10**decimals), 0)
                if quote and quote.get("outAmount"):
                    sol_per_token = int(quote.get("outAmount")) / 10**9
                    current_price = sol_per_token * sol_price
            except Exception: pass
            
            if current_price is None:
                logging.warning(f"لا يمكن الحصول على السعر الحالي لـ {trade.symbol}. قد تكون السيولة سُحبت بالكامل.")
                await smart_sell_token(client, token_addr, "فشل جلب السعر", trade, trade.purchase_time, emergency=True)
                tokens_to_remove.append(token_addr)
                continue
            
            trade.price_checks += 1
            trade.last_check_time = current_time_utc
            
            profit_percentage = ((current_price - trade.purchase_price) / trade.purchase_price) * 100
            concentration_str = f"{current_concentration:.1%}" if current_concentration is not None else "..."
            log_prefix = "🚨" if time_held_seconds < SMART_STRATEGY['HYPER_VIGILANCE_DURATION_SECONDS'] else "🛡️"
            logging.info(f"{log_prefix} مراقبة {trade.symbol}: ربح {profit_percentage:.1f}% | تركيز {concentration_str} | وقت {time_held_seconds:.0f}s")
            
            decision, reason = smart_bot_state.monitor.get_smart_decision(trade, current_price, int(time_held_seconds))
            
            if decision == "SELL":
                if await smart_sell_token(client, token_addr, reason, trade, trade.purchase_time) is not None:
                    tokens_to_remove.append(token_addr)
                    
        except Exception as e:
            logging.exception(f"خطأ أثناء مراقبة قنص ذكي {token_addr}: {e}")
            tokens_to_remove.append(token_addr)
    
    for token_addr in set(tokens_to_remove):
        if token_addr in smart_bot_state.monitor.active_trades:
            trade = smart_bot_state.monitor.active_trades.pop(token_addr)
            logging.info(f"🏁 انتهاء قنص ذكي {trade.symbol}")

# ==============================================================================
# ==== PRINT SMART STATS ====
# ==============================================================================

async def print_smart_stats():
    stats = smart_bot_state.stats
    session_duration = (datetime.now(timezone.utc) - stats['session_start']).total_seconds() / 3600
    success_rate = (stats['successful_snipes'] / stats['tokens_sniped']) * 100 if stats['tokens_sniped'] > 0 else 0
    selection_stats = smart_bot_state.token_selector.selection_stats
    selection_rate = (selection_stats['selected'] / selection_stats['total_analyzed']) * 100 if selection_stats['total_analyzed'] > 0 else 0
    
    # إحصائيات المصادر
    source_stats_text = ""
    try:
        source_stats = unified_source_manager.get_source_statistics()
        source_stats_text = "\n📊 إحصائيات المصادر:"
        for source_name, source_data in source_stats.items():
            source_stats_text += f"\n  • {source_name.upper()}: {source_data['total_tokens']} عملة | نجاح: {source_data['success_rate']}"
    except Exception as e:
        logging.error(f"خطأ في جلب إحصائيات المصادر: {e}")
    
    logging.info(f"""
🚀 إحصائيات القنص الذكي الموحد (جلسة {session_duration:.1f}h):
• العملات المحللة: {stats['tokens_analyzed']}
• العملات المقنوصة: {stats['tokens_sniped']}
• رفض بسبب التركيز: {selection_stats.get('rejected_concentration', 0)}
• رفض بسبب الحظر: {selection_stats.get('rejected_blocked_address', 0)}
• قنصات ناجحة: {stats['successful_snipes']}
• قنصات فاشلة: {stats['failed_snipes']}
• معدل النجاح: {success_rate:.1f}%
• إجمالي الربح/الخسارة: ${stats['total_profit_loss']:.2f}
• معدل الاختيار الذكي: {selection_rate:.1f}%
• الصفقات النشطة: {len(smart_bot_state.monitor.active_trades)}{source_stats_text}""")

# ==============================================================================
# ==== MAIN FUNCTION ====
# ==============================================================================

# إنشاء المثيلات العامة
smart_bot_state = SmartBotState()
unified_source_manager = UnifiedTokenSourceManager()

async def main():
    mode = "محاكاة ذكية (SMART SIMULATION)" if TRADING_CONFIG['SIMULATION_MODE'] else "قنص ذكي حقيقي (LIVE SMART SNIPER)"
    
    # تحديد المصادر المفعلة
    enabled_sources = []
    if TRADING_CONFIG['ENABLE_PUMPPORTAL']:
        enabled_sources.append("PumpPortal")
    if TRADING_CONFIG['ENABLE_RAYDIUM']:
        enabled_sources.append("Raydium")
    
    sources_text = " + ".join(enabled_sources) if enabled_sources else "لا توجد مصادر مفعلة"
    
    start_message = f"""🚀 <b>Unified Smart Sniper Bot Online (v6.0.0)</b>

- <b>الوضع الحالي: {mode}</b>
- 🔗 <b>المصادر المفعلة: {sources_text}</b>
- ❌ <b>GeckoTerminal: تم إلغاؤه نهائياً</b>
- 🛡️ <b>حماية من هجمات الساندويتش (انزلاق 2.5%)</b>
- 🚨 <b>وضع اليقظة المحسن (فحص كل 2 ثانية)</b>
- 🚫 <b>حظر العناوين المنتهية بـ: {', '.join(SMART_CONFIG['BLOCKED_ADDRESS_ENDINGS'])}</b>
- 📊 <b>إحصائيات مفصلة لكل مصدر</b>
- 🎯 <b>ملف واحد موحد</b>"""
    
    await send_telegram_message(start_message)
    
    # تهيئة المصادر
    logging.info("🔧 تهيئة المصادر...")
    if await unified_source_manager.initialize():
        logging.info("✅ تم تهيئة المصادر بنجاح")
    else:
        logging.error("❌ فشل تهيئة المصادر")
        return
    
    async with AsyncClient(RPC_URL, commitment="confirmed") as client:
        iteration_count = 0
        last_stats_report = datetime.now()
        
        try:
            while True:
                try:
                    iteration_count += 1
                    await monitor_smart_trades(client)
                    
                    if (datetime.now() - last_stats_report).total_seconds() > 600:
                        await print_smart_stats()
                        last_stats_report = datetime.now()
                    
                    if len(smart_bot_state.monitor.active_trades) < TRADING_CONFIG['MAX_ACTIVE_TRADES']:
                        # جلب العملات الجديدة من المصادر الموحدة
                        new_tokens = await unified_source_manager.get_new_tokens(TRADING_CONFIG['MULTI_SOURCE_LIMIT'])
                        if not new_tokens:
                            logging.debug("--- لم يتم العثور على عملات جديدة.")
                        
                        for token in new_tokens:
                            if len(smart_bot_state.monitor.active_trades) >= TRADING_CONFIG['MAX_ACTIVE_TRADES']:
                                break
                            
                            token_id = token['id']
                            if (token_id in smart_bot_state.processed_tokens or token_id in smart_bot_state.monitor.active_trades):
                                continue
                            
                            smart_bot_state.processed_tokens.add(token_id)
                            smart_bot_state.stats['tokens_analyzed'] += 1
                            
                            analysis_start = time.time()
                            
                                                        momentum = await smart_bot_state.token_selector.analyze_token_momentum(token)
                            age_sec = momentum.get('age_minutes', -1) * 60 if momentum.get('age_minutes', -1) >= 0 else 9999
                            skip_window = SMART_CONFIG.get('SKIP_HOLDERS_FOR_FIRST_SECONDS', 0)
                            holders_count, concentration = (None, None)
                            if age_sec >= skip_window:
                                holders_count, concentration = await get_token_supply_and_holders(client, token_id)
                            else:
                                # داخل النافذة السريعة: تجاهل تحذير الحاملين
                                holders_count, concentration = (None, None)
                            token['concentration'] = concentration
                            quality_score, _ = smart_bot_state.token_selector.calculate_quality_score(token, holders_count, concentration, momentum)
                            
                            should_snipe, reason = smart_bot_state.token_selector.should_select_token(token, quality_score, momentum)
                            
                            smart_bot_state.token_selector.update_stats(should_snipe, reason, quality_score)
                            
                            if should_snipe:
                                source_emoji = {"pumpportal": "🚀", "raydium": "⚡"}.get(token.get('source', ''), "🔍")
                                logging.info(f"🧠 فرصة قنص ذكي مكتشفة {source_emoji}: {token['symbol']} (جودة: {quality_score:.1f}, تركيز: {concentration:.1%}, مصدر: {token.get('source', 'unknown')})")
                                
                                balance_sufficient, balance_info = await smart_bot_state.balance_checker.check_sufficient_balance(client, wallet, TRADING_CONFIG['PURCHASE_AMOUNT_USD'])
                                
                                if not balance_sufficient:
                                    logging.error(f"رصيد غير كاف، تخطي القنص. السبب: {balance_info.get('reason', 'N/A')}")
                                    continue

                                purchase_amount = balance_info.get('suggested_amount', TRADING_CONFIG['PURCHASE_AMOUNT_USD'])
                                if 'suggested_amount' in balance_info:
                                    logging.info(f"💡 تعديل مبلغ الشراء إلى ${purchase_amount:.2f} بسبب الرصيد.")

                                snipe_result = await smart_snipe_token(client, token, purchase_amount, quality_score, momentum, time.time() - analysis_start, concentration)
                                
                                if all(snipe_result):
                                    _, p_price, q_score, momentum_data, a_time, initial_concentration = snipe_result
                                    smart_bot_state.monitor.add_smart_trade(
                                        token_id, token['pool_address'], token['symbol'], p_price, q_score,
                                        momentum_data['momentum_score'], momentum_data['direction'],
                                        momentum_data['buy_sell_ratio'], a_time, token['liquidity_usd'],
                                        initial_concentration
                                    )
                            else:
                                if quality_score > 40 or "تركيز" in reason or "محظور" in reason:
                                    source_info = f"({token.get('source', 'unknown')})"
                                    logging.info(f"🚫 تم رفض {token['symbol']} {source_info} - {reason} (جودة: {quality_score:.1f})")
                    
                    if iteration_count % 200 == 0:
                        if len(smart_bot_state.processed_tokens) > 2000:
                            smart_bot_state.processed_tokens = set(list(smart_bot_state.processed_tokens)[-1000:])
                    
                except Exception as e:
                    logging.exception(f"خطأ في الحلقة الرئيسية للقنص الذكي: {e}")
                
                await asyncio.sleep(SMART_CONFIG['CHECK_INTERVAL_SECONDS'])
                
        except KeyboardInterrupt:
            logging.info("🛑 تم إيقاف البوت بواسطة المستخدم")
        finally:
            # إغلاق المصادر
            logging.info("🔌 إغلاق المصادر...")
            await unified_source_manager.shutdown()

if __name__ == "__main__":
    logging.info("🚀 بدء تشغيل Unified Smart Sniper Bot v6.0.4 CLEAN (Single File - No Gecko)")
    logging.info("🔗 المصادر المتاحة: PumpPortal + Raydium فقط")
    logging.info("❌ تم إلغاء GeckoTerminal نهائياً")
    logging.info("🛡️ نظام حماية مُحصّن: حظر العناوين | رفض التركيز العالي | بيع طارئ معزز!")
    asyncio.run(main())
