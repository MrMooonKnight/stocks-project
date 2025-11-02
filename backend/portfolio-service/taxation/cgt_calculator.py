"""
Capital Gains Tax (CGT) Calculator for Pakistani Tax System
Based on FBR regulations for FY 2025-26
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Dict, List, Tuple
from portfolios.models import Transaction, Asset, Portfolio


class CGTCalculator:
    """
    Calculates Capital Gains Tax for Pakistani investors based on:
    - Asset type (listed securities, mutual funds)
    - Acquisition date
    - Holding period
    - Tax filer status
    """
    
    # CGT Rates for Filers (FY 2025-26)
    CGT_RATES = {
        'listed_securities_old': {
            # Acquired between 1 Jul 2022 - 30 Jun 2024
            (0, 365): Decimal('0.15'),      # < 1 year: 15%
            (365, 730): Decimal('0.125'),   # 1-2 years: 12.5%
            (730, 1095): Decimal('0.10'),   # 2-3 years: 10%
            (1095, 1460): Decimal('0.075'), # 3-4 years: 7.5%
            (1460, 1825): Decimal('0.05'),  # 4-5 years: 5%
            (1825, 2190): Decimal('0.025'), # 5-6 years: 2.5%
            (2190, None): Decimal('0.00'),  # > 6 years: 0%
        },
        'listed_securities_new': {
            # Acquired on or after 1 Jul 2024
            (0, None): Decimal('0.15'),     # Any: 15%
        },
        'mutual_fund_stock': {
            # Acquired on or after 1 Jul 2025
            (0, None): Decimal('0.15'),     # Any: 15%
        },
        'mutual_fund_other_individual': {
            # Acquired on or after 1 Jul 2025 (Individual)
            (0, None): Decimal('0.15'),     # Any: 15%
        },
        'mutual_fund_other_company': {
            # Acquired on or after 1 Jul 2025 (Company)
            (0, None): Decimal('0.25'),     # Any: 25%
        },
    }
    
    OLD_REGIME_START = date(2022, 7, 1)
    OLD_REGIME_END = date(2024, 6, 30)
    NEW_REGIME_START = date(2024, 7, 1)
    MUTUAL_FUND_NEW_START = date(2025, 7, 1)
    
    def __init__(self, user_is_filer: bool = True, user_type: str = 'individual'):
        """
        Initialize calculator.
        
        Args:
            user_is_filer: Whether user is a tax filer
            user_type: 'individual' or 'company'
        """
        self.user_is_filer = user_is_filer
        self.user_type = user_type
    
    def calculate_cgt_for_transaction(
        self,
        sell_transaction: Transaction,
        buy_transactions: List[Transaction]
    ) -> Dict:
        """
        Calculate CGT for a sell transaction using FIFO method.
        
        Args:
            sell_transaction: The sell transaction
            buy_transactions: List of buy transactions (should be ordered by date)
        
        Returns:
            Dictionary with CGT calculation details
        """
        asset = sell_transaction.asset
        sell_date = sell_transaction.transaction_date
        sell_quantity = float(sell_transaction.quantity)
        sell_price = float(sell_transaction.price_per_unit)
        
        # Determine asset category
        asset_category = self._get_asset_category(asset)
        
        # Apply FIFO to match sell with buy transactions
        remaining_sell_qty = sell_quantity
        matched_lots = []
        
        for buy_transaction in sorted(buy_transactions, key=lambda t: (t.transaction_date, t.created_at)):
            if remaining_sell_qty <= 0:
                break
            
            buy_date = buy_transaction.transaction_date
            buy_quantity = float(buy_transaction.quantity)
            buy_price = float(buy_transaction.price_per_unit)
            
            # Calculate how much of this lot is being sold
            qty_from_lot = min(remaining_sell_qty, buy_quantity)
            
            # Calculate holding period
            holding_days = (sell_date - buy_date).days
            
            # Calculate capital gain
            capital_gain = (sell_price - buy_price) * qty_from_lot
            
            # Get CGT rate
            cgt_rate = self._get_cgt_rate(
                asset_category,
                buy_date,
                holding_days
            )
            
            # Calculate CGT
            if capital_gain > 0:
                cgt_amount = capital_gain * cgt_rate
            else:
                cgt_amount = Decimal('0')  # No tax on losses
            
            matched_lots.append({
                'buy_date': buy_date.isoformat(),
                'sell_date': sell_date.isoformat(),
                'quantity': qty_from_lot,
                'buy_price': buy_price,
                'sell_price': sell_price,
                'capital_gain': float(capital_gain),
                'holding_days': holding_days,
                'cgt_rate': float(cgt_rate),
                'cgt_amount': float(cgt_amount),
            })
            
            remaining_sell_qty -= qty_from_lot
        
        total_cgt = sum(lot['cgt_amount'] for lot in matched_lots)
        total_capital_gain = sum(lot['capital_gain'] for lot in matched_lots)
        
        return {
            'sell_transaction_id': str(sell_transaction.transaction_id),
            'asset_symbol': asset.symbol,
            'asset_category': asset_category,
            'sell_date': sell_date.isoformat(),
            'sell_quantity': sell_quantity,
            'sell_price': sell_price,
            'total_capital_gain': float(total_capital_gain),
            'total_cgt': float(total_cgt),
            'effective_cgt_rate': float(total_cgt / total_capital_gain) if total_capital_gain > 0 else 0,
            'matched_lots': matched_lots,
        }
    
    def calculate_portfolio_cgt(
        self,
        portfolio: Portfolio,
        from_date: date = None,
        to_date: date = None
    ) -> Dict:
        """
        Calculate total CGT for all realized gains in a portfolio for a period.
        
        Args:
            portfolio: Portfolio instance
            from_date: Start date (optional)
            to_date: End date (optional, defaults to today)
        
        Returns:
            Dictionary with total CGT summary
        """
        if to_date is None:
            to_date = date.today()
        
        # Get all sell transactions in period
        sell_transactions = Transaction.objects.filter(
            portfolio=portfolio,
            transaction_type='sell'
        )
        
        if from_date:
            sell_transactions = sell_transactions.filter(transaction_date__gte=from_date)
        if to_date:
            sell_transactions = sell_transactions.filter(transaction_date__lte=to_date)
        
        sell_transactions = sell_transactions.order_by('transaction_date')
        
        total_cgt = Decimal('0')
        total_capital_gains = Decimal('0')
        transaction_details = []
        
        for sell_transaction in sell_transactions:
            # Get all buy transactions for this asset before the sell date
            buy_transactions = Transaction.objects.filter(
                portfolio=portfolio,
                asset=sell_transaction.asset,
                transaction_type='buy',
                transaction_date__lte=sell_transaction.transaction_date
            ).order_by('transaction_date', 'created_at')
            
            calculation = self.calculate_cgt_for_transaction(
                sell_transaction,
                list(buy_transactions)
            )
            
            total_cgt += Decimal(str(calculation['total_cgt']))
            total_capital_gains += Decimal(str(calculation['total_capital_gain']))
            transaction_details.append(calculation)
        
        return {
            'portfolio_id': str(portfolio.portfolio_id),
            'period_start': from_date.isoformat() if from_date else None,
            'period_end': to_date.isoformat(),
            'total_capital_gains': float(total_capital_gains),
            'total_cgt': float(total_cgt),
            'transaction_count': len(transaction_details),
            'transactions': transaction_details,
        }
    
    def _get_asset_category(self, asset: Asset) -> str:
        """Determine asset category for CGT rate lookup."""
        if asset.asset_type == 'stock':
            return 'listed_securities'
        elif asset.asset_type == 'mutual_fund':
            # In real implementation, check if it's a stock fund or other
            # For now, default to stock fund
            if self.user_type == 'company':
                return 'mutual_fund_other_company'
            else:
                return 'mutual_fund_other_individual'
        else:
            # Gold and other assets may have different rules
            return 'listed_securities'
    
    def _get_cgt_rate(
        self,
        asset_category: str,
        acquisition_date: date,
        holding_days: int
    ) -> Decimal:
        """Get CGT rate based on asset category, acquisition date, and holding period."""
        if not self.user_is_filer:
            # Non-filers typically pay higher rates (implementation needed)
            return Decimal('0.15')  # Placeholder
        
        if asset_category == 'listed_securities':
            if self.OLD_REGIME_START <= acquisition_date <= self.OLD_REGIME_END:
                # Old regime rates
                rates = self.CGT_RATES['listed_securities_old']
                return self._get_rate_from_holding_period(rates, holding_days)
            elif acquisition_date >= self.NEW_REGIME_START:
                # New regime: flat 15%
                return self.CGT_RATES['listed_securities_new'][(0, None)]
        
        elif asset_category.startswith('mutual_fund'):
            if acquisition_date >= self.MUTUAL_FUND_NEW_START:
                return self.CGT_RATES[asset_category][(0, None)]
        
        # Default to 15% if no specific rule matches
        return Decimal('0.15')
    
    def _get_rate_from_holding_period(
        self,
        rates: Dict[Tuple, Decimal],
        holding_days: int
    ) -> Decimal:
        """Find the appropriate rate for a holding period."""
        for (min_days, max_days), rate in rates.items():
            if holding_days >= min_days:
                if max_days is None or holding_days < max_days:
                    return rate
        
        # Return highest rate if no match (shouldn't happen)
        return max(rates.values())



