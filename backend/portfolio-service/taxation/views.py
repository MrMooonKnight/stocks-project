from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum
from portfolios.models import Portfolio
from .cgt_calculator import CGTCalculator
from .zakat_calculator import ZakatCalculator


class TaxationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def cgt(self, request):
        """Calculate Capital Gains Tax for a portfolio."""
        portfolio_id = request.query_params.get('portfolio_id')
        from_date = request.query_params.get('from_date')
        to_date = request.query_params.get('to_date')
        
        try:
            portfolio = Portfolio.objects.get(portfolio_id=portfolio_id, user=request.user)
        except Portfolio.DoesNotExist:
            return Response({'error': 'Portfolio not found'}, status=404)
        
        # Parse dates if provided
        from datetime import datetime
        from_date_obj = datetime.fromisoformat(from_date).date() if from_date else None
        to_date_obj = datetime.fromisoformat(to_date).date() if to_date else None
        
        # Initialize calculator
        user = request.user
        calculator = CGTCalculator(
            user_is_filer=user.is_filer,
            user_type='individual'  # Could be determined from user model
        )
        
        # Calculate CGT
        result = calculator.calculate_portfolio_cgt(
            portfolio,
            from_date=from_date_obj,
            to_date=to_date_obj
        )
        
        return Response(result)

    @action(detail=False, methods=['get'])
    def zakat_market_value(self, request):
        """Calculate Zakat using Market Value Method."""
        portfolio_id = request.query_params.get('portfolio_id')
        
        try:
            portfolio = Portfolio.objects.get(portfolio_id=portfolio_id, user=request.user)
        except Portfolio.DoesNotExist:
            return Response({'error': 'Portfolio not found'}, status=404)
        
        # Get current gold price (would come from asset price history)
        # For now, use a default or fetch from settings
        from django.conf import settings
        current_gold_price = getattr(settings, 'CURRENT_GOLD_PRICE_PER_GRAM', 0)
        
        calculator = ZakatCalculator(
            current_gold_price_per_gram=current_gold_price
        )
        
        result = calculator.calculate_portfolio_zakat_market_value(portfolio)
        
        return Response(result)

    @action(detail=False, methods=['get'])
    def zakat_zakatable_assets(self, request):
        """Calculate Zakat using Zakatable Assets Method."""
        portfolio_id = request.query_params.get('portfolio_id')
        long_term_days = int(request.query_params.get('long_term_days', 365))
        
        try:
            portfolio = Portfolio.objects.get(portfolio_id=portfolio_id, user=request.user)
        except Portfolio.DoesNotExist:
            return Response({'error': 'Portfolio not found'}, status=404)
        
        # Get current gold price
        from django.conf import settings
        current_gold_price = getattr(settings, 'CURRENT_GOLD_PRICE_PER_GRAM', 0)
        
        calculator = ZakatCalculator(
            current_gold_price_per_gram=current_gold_price
        )
        
        result = calculator.calculate_portfolio_zakat_zakatable_assets(
            portfolio,
            long_term_holding_days=long_term_days
        )
        
        return Response(result)



