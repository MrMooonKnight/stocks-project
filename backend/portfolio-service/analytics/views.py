from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.conf import settings
from django.db.models import Q
from datetime import datetime, timedelta
from portfolios.models import Portfolio, AssetPriceHistory, Transaction
import pandas as pd
import numpy as np


class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def volatility(self, request):
        """Calculate portfolio volatility (standard deviation of returns)."""
        portfolio_id = request.query_params.get('portfolio_id')
        time_period = int(request.query_params.get('time_period', 252))  # Default 1 year
        
        try:
            portfolio = Portfolio.objects.get(portfolio_id=portfolio_id, user=request.user)
        except Portfolio.DoesNotExist:
            return Response({'error': 'Portfolio not found'}, status=404)
        
        # Get portfolio value history
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=time_period)
        
        # Calculate daily portfolio values
        daily_values = []
        current_date = start_date
        
        while current_date <= end_date:
            # Calculate portfolio value for this date
            value = self._calculate_portfolio_value(portfolio, current_date)
            if value:
                daily_values.append({
                    'date': current_date,
                    'value': value
                })
            current_date += timedelta(days=1)
        
        if len(daily_values) < 2:
            return Response({'error': 'Insufficient data for volatility calculation'}, status=400)
        
        # Convert to DataFrame
        df = pd.DataFrame(daily_values)
        df['returns'] = df['value'].pct_change()
        df = df.dropna()
        
        if len(df) < 2:
            return Response({'error': 'Insufficient data for volatility calculation'}, status=400)
        
        # Calculate daily standard deviation
        daily_std = df['returns'].std()
        
        # Annualize (assuming 252 trading days)
        annualized_volatility = daily_std * np.sqrt(252)
        
        return Response({
            'volatility': float(annualized_volatility),
            'daily_volatility': float(daily_std),
            'period_days': len(daily_values),
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
        })

    @action(detail=False, methods=['get'])
    def sharpe_ratio(self, request):
        """Calculate Sharpe Ratio for a portfolio."""
        portfolio_id = request.query_params.get('portfolio_id')
        time_period = int(request.query_params.get('time_period', 252))
        
        try:
            portfolio = Portfolio.objects.get(portfolio_id=portfolio_id, user=request.user)
        except Portfolio.DoesNotExist:
            return Response({'error': 'Portfolio not found'}, status=404)
        
        # Get risk-free rate from settings
        risk_free_rate = settings.RISK_FREE_RATE  # Annual rate
        
        # Calculate portfolio returns
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=time_period)
        
        daily_values = []
        current_date = start_date
        
        while current_date <= end_date:
            value = self._calculate_portfolio_value(portfolio, current_date)
            if value:
                daily_values.append({
                    'date': current_date,
                    'value': value
                })
            current_date += timedelta(days=1)
        
        if len(daily_values) < 2:
            return Response({'error': 'Insufficient data for Sharpe Ratio calculation'}, status=400)
        
        # Calculate returns
        df = pd.DataFrame(daily_values)
        df['returns'] = df['value'].pct_change()
        df = df.dropna()
        
        if len(df) < 2:
            return Response({'error': 'Insufficient data for Sharpe Ratio calculation'}, status=400)
        
        # Calculate average daily return
        avg_daily_return = df['returns'].mean()
        
        # Annualize average return
        annualized_return = avg_daily_return * 252
        
        # Calculate volatility
        daily_std = df['returns'].std()
        annualized_volatility = daily_std * np.sqrt(252)
        
        # Calculate Sharpe Ratio
        if annualized_volatility == 0:
            sharpe_ratio = 0
        else:
            sharpe_ratio = (annualized_return - risk_free_rate) / annualized_volatility
        
        return Response({
            'sharpe_ratio': float(sharpe_ratio),
            'annualized_return': float(annualized_return),
            'risk_free_rate': float(risk_free_rate),
            'volatility': float(annualized_volatility),
            'period_days': len(daily_values),
        })

    def _calculate_portfolio_value(self, portfolio, as_of_date):
        """Calculate portfolio value as of a specific date."""
        total_value = 0
        
        # Get all assets in portfolio
        assets = Asset.objects.filter(transactions__portfolio=portfolio).distinct()
        
        for asset in assets:
            # Calculate quantity held
            buy_qty = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='buy',
                transaction_date__lte=as_of_date
            ).aggregate(total=Sum('quantity'))['total'] or 0
            
            sell_qty = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='sell',
                transaction_date__lte=as_of_date
            ).aggregate(total=Sum('quantity'))['total'] or 0
            
            quantity = float(buy_qty - sell_qty)
            
            if quantity <= 0:
                continue
            
            # Get price as of date
            price_record = AssetPriceHistory.objects.filter(
                asset=asset,
                date__lte=as_of_date
            ).order_by('-date').first()
            
            if price_record:
                total_value += float(price_record.close * quantity)
        
        return total_value if total_value > 0 else None



