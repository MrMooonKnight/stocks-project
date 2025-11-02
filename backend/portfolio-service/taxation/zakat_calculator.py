"""
Zakat Calculation Module for Pakistani Investors
Supports two methods: Market Value and Zakatable Assets
"""
from decimal import Decimal
from typing import Dict, List
from datetime import date
from django.db.models import Sum
from portfolios.models import Portfolio, Asset, Transaction


class ZakatCalculator:
    """
    Calculates Zakat obligation for investments.
    Supports:
    1. Market Value Method (for short-term traders)
    2. Zakatable Assets Method (for long-term investors)
    """
    
    ZAKAT_RATE = Decimal('0.025')  # 2.5%
    LONG_TERM_PROXY_RATE = Decimal('0.25')  # 25% of market value for long-term holdings
    NISAB_GOLD_GRAMS = Decimal('87.48')  # Nisab threshold in grams of gold
    
    def __init__(self, current_gold_price_per_gram: Decimal = None):
        """
        Initialize calculator.
        
        Args:
            current_gold_price_per_gram: Current 24K gold price per gram in PKR
        """
        self.current_gold_price_per_gram = current_gold_price_per_gram or Decimal('0')
    
    def calculate_nisab_threshold(self) -> Decimal:
        """
        Calculate current Nisab threshold based on gold price.
        
        Returns:
            Nisab threshold in PKR
        """
        if self.current_gold_price_per_gram > 0:
            return self.NISAB_GOLD_GRAMS * self.current_gold_price_per_gram
        return Decimal('0')
    
    def calculate_portfolio_zakat_market_value(
        self,
        portfolio: Portfolio,
        include_gold: bool = True,
        include_mutual_funds: bool = True,
        include_cash: bool = True
    ) -> Dict:
        """
        Calculate Zakat using Market Value Method (for short-term traders).
        Applies 2.5% to total current market value of Zakatable assets.
        
        Args:
            portfolio: Portfolio instance
            include_gold: Whether to include gold holdings
            include_mutual_funds: Whether to include mutual funds
            include_cash: Whether to include cash balances
        
        Returns:
            Dictionary with Zakat calculation details
        """
        total_zakatable_value = Decimal('0')
        asset_breakdown = []
        
        # Calculate holdings value for each asset
        assets = Asset.objects.filter(transactions__portfolio=portfolio).distinct()
        
        for asset in assets:
            # Calculate quantity
            buy_qty = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='buy'
            ).aggregate(total=Sum('quantity'))['total'] or Decimal('0')
            
            sell_qty = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='sell'
            ).aggregate(total=Sum('quantity'))['total'] or Decimal('0')
            
            quantity = float(buy_qty - sell_qty)
            
            if quantity <= 0:
                continue
            
            # Determine if asset is Zakatable
            is_zakatable = False
            if asset.asset_type == 'stock':
                is_zakatable = True  # All stocks are Zakatable
            elif asset.asset_type == 'mutual_fund' and include_mutual_funds:
                is_zakatable = True
            elif asset.asset_type in ['gold_physical', 'gold_etf'] and include_gold:
                is_zakatable = True
            
            if not is_zakatable:
                continue
            
            # Get current price
            latest_price = asset.price_history.order_by('-date').first()
            if not latest_price:
                continue
            
            current_value = Decimal(str(latest_price.close)) * Decimal(str(quantity))
            total_zakatable_value += current_value
            
            asset_breakdown.append({
                'asset_symbol': asset.symbol,
                'asset_name': asset.name,
                'asset_type': asset.asset_type,
                'quantity': quantity,
                'current_price': float(latest_price.close),
                'current_value': float(current_value),
            })
        
        # Add cash if applicable
        cash_value = Decimal('0')  # Would come from a separate cash balance model
        if include_cash:
            total_zakatable_value += cash_value
        
        # Calculate Zakat
        zakat_amount = total_zakatable_value * self.ZAKAT_RATE
        
        # Check Nisab threshold
        nisab_threshold = self.calculate_nisab_threshold()
        is_above_nisab = total_zakatable_value >= nisab_threshold
        
        return {
            'method': 'market_value',
            'portfolio_id': str(portfolio.portfolio_id),
            'total_zakatable_value': float(total_zakatable_value),
            'zakat_rate': float(self.ZAKAT_RATE),
            'zakat_amount': float(zakat_amount) if is_above_nisab else 0,
            'nisab_threshold': float(nisab_threshold),
            'is_above_nisab': is_above_nisab,
            'asset_breakdown': asset_breakdown,
            'cash_value': float(cash_value),
        }
    
    def calculate_portfolio_zakat_zakatable_assets(
        self,
        portfolio: Portfolio,
        long_term_holding_days: int = 365
    ) -> Dict:
        """
        Calculate Zakat using Zakatable Assets Method (for long-term investors).
        For long-term holdings, applies 2.5% to 25% of market value (proxy for Zakatable assets).
        For short-term holdings, applies 2.5% to full market value.
        
        Args:
            portfolio: Portfolio instance
            long_term_holding_days: Number of days to consider as "long-term"
        
        Returns:
            Dictionary with Zakat calculation details
        """
        today = date.today()
        total_zakatable_value = Decimal('0')
        asset_breakdown = []
        
        assets = Asset.objects.filter(transactions__portfolio=portfolio).distinct()
        
        for asset in assets:
            # Get earliest buy transaction to determine holding period
            earliest_buy = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='buy'
            ).order_by('transaction_date').first()
            
            if not earliest_buy:
                continue
            
            # Calculate quantity
            buy_qty = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='buy'
            ).aggregate(total=Sum('quantity'))['total'] or Decimal('0')
            
            sell_qty = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='sell'
            ).aggregate(total=Sum('quantity'))['total'] or Decimal('0')
            
            quantity = float(buy_qty - sell_qty)
            
            if quantity <= 0:
                continue
            
            # Get current price
            latest_price = asset.price_history.order_by('-date').first()
            if not latest_price:
                continue
            
            current_value = Decimal(str(latest_price.close)) * Decimal(str(quantity))
            
            # Calculate holding period
            holding_days = (today - earliest_buy.transaction_date).days
            is_long_term = holding_days >= long_term_holding_days
            
            # Apply proxy rate for long-term holdings
            if is_long_term and asset.asset_type == 'stock':
                zakatable_value = current_value * self.LONG_TERM_PROXY_RATE
            else:
                zakatable_value = current_value
            
            total_zakatable_value += zakatable_value
            
            asset_breakdown.append({
                'asset_symbol': asset.symbol,
                'asset_name': asset.name,
                'asset_type': asset.asset_type,
                'quantity': quantity,
                'current_price': float(latest_price.close),
                'current_value': float(current_value),
                'holding_days': holding_days,
                'is_long_term': is_long_term,
                'zakatable_value': float(zakatable_value),
            })
        
        # Calculate Zakat
        zakat_amount = total_zakatable_value * self.ZAKAT_RATE
        
        # Check Nisab threshold
        nisab_threshold = self.calculate_nisab_threshold()
        is_above_nisab = total_zakatable_value >= nisab_threshold
        
        return {
            'method': 'zakatable_assets',
            'portfolio_id': str(portfolio.portfolio_id),
            'total_zakatable_value': float(total_zakatable_value),
            'zakat_rate': float(self.ZAKAT_RATE),
            'zakat_amount': float(zakat_amount) if is_above_nisab else 0,
            'nisab_threshold': float(nisab_threshold),
            'is_above_nisab': is_above_nisab,
            'long_term_threshold_days': long_term_holding_days,
            'asset_breakdown': asset_breakdown,
        }

