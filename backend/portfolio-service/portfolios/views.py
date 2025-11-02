from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, F, Q, DecimalField
from django.utils import timezone
from datetime import timedelta
from .models import Portfolio, Asset, Transaction, Dividend
from .serializers import (
    PortfolioSerializer, AssetSerializer, TransactionSerializer,
    DividendSerializer
)


class UserSummaryViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def _get_portfolio_holdings(self, portfolio):
        """Helper method to get portfolio holdings."""
        holdings = []
        assets = Asset.objects.filter(transactions__portfolio=portfolio).distinct()
        
        for asset in assets:
            buy_transactions = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='buy'
            ).order_by('transaction_date', 'created_at')
            
            sell_transactions = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='sell'
            ).order_by('transaction_date', 'created_at')
            
            total_bought = buy_transactions.aggregate(
                total=Sum('quantity')
            )['total'] or 0
            
            total_sold = sell_transactions.aggregate(
                total=Sum('quantity')
            )['total'] or 0
            
            quantity = float(total_bought - total_sold)
            
            if quantity <= 0:
                continue
            
            total_cost = sum(
                float(t.quantity * t.price_per_unit) for t in buy_transactions
            )
            avg_cost_per_unit = total_cost / float(total_bought) if total_bought > 0 else 0
            
            latest_price = asset.price_history.order_by('-date').first()
            current_price = float(latest_price.close) if latest_price else None
            current_value = current_price * quantity if current_price else None
            gain_loss = current_value - (avg_cost_per_unit * quantity) if current_value else None
            gain_loss_percent = (gain_loss / (avg_cost_per_unit * quantity) * 100) if gain_loss and quantity > 0 else None
            
            holdings.append({
                'asset_id': str(asset.asset_id),
                'quantity': quantity,
                'avg_cost_per_unit': avg_cost_per_unit,
                'current_price': current_price,
                'current_value': current_value,
                'gain_loss': gain_loss,
                'gain_loss_percent': gain_loss_percent,
            })
        
        return holdings


class PortfolioViewSet(viewsets.ModelViewSet):
    serializer_class = PortfolioSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Portfolio.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['get'])
    def holdings(self, request, pk=None):
        """Get all holdings for a portfolio with current valuations."""
        portfolio = self.get_object()
        
        # Get all buy transactions grouped by asset
        holdings = []
        assets = Asset.objects.filter(transactions__portfolio=portfolio).distinct()
        
        for asset in assets:
            # Calculate holdings using FIFO
            buy_transactions = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='buy'
            ).order_by('transaction_date', 'created_at')
            
            sell_transactions = Transaction.objects.filter(
                portfolio=portfolio,
                asset=asset,
                transaction_type='sell'
            ).order_by('transaction_date', 'created_at')
            
            # Simple quantity calculation (FIFO logic would be more complex)
            total_bought = buy_transactions.aggregate(
                total=Sum('quantity')
            )['total'] or 0
            
            total_sold = sell_transactions.aggregate(
                total=Sum('quantity')
            )['total'] or 0
            
            quantity = float(total_bought - total_sold)
            
            if quantity <= 0:
                continue
            
            # Calculate average cost
            total_cost = sum(
                float(t.quantity * t.price_per_unit) for t in buy_transactions
            )
            avg_cost_per_unit = total_cost / float(total_bought) if total_bought > 0 else 0
            
            # Get current price from latest price history
            latest_price = asset.price_history.order_by('-date').first()
            current_price = float(latest_price.close) if latest_price else None
            current_value = current_price * quantity if current_price else None
            gain_loss = current_value - (avg_cost_per_unit * quantity) if current_value else None
            gain_loss_percent = (gain_loss / (avg_cost_per_unit * quantity) * 100) if gain_loss and quantity > 0 else None
            
            holdings.append({
                'holding_id': str(asset.asset_id),
                'portfolio_id': str(portfolio.portfolio_id),
                'asset_id': str(asset.asset_id),
                'asset_symbol': asset.symbol,
                'asset_name': asset.name,
                'quantity': quantity,
                'avg_cost_per_unit': avg_cost_per_unit,
                'current_price': current_price,
                'current_value': current_value,
                'gain_loss': gain_loss,
                'gain_loss_percent': gain_loss_percent,
            })
        
        return Response(holdings)

    @action(detail=True, methods=['get'])
    def transactions(self, request, pk=None):
        """Get all transactions for a portfolio."""
        portfolio = self.get_object()
        transactions = Transaction.objects.filter(portfolio=portfolio)
        serializer = TransactionSerializer(transactions, many=True)
        return Response(serializer.data)


class AssetViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'symbol'


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(portfolio__user=self.request.user)

    def perform_create(self, serializer):
        portfolio_id = self.request.data.get('portfolio_id')
        portfolio = Portfolio.objects.get(portfolio_id=portfolio_id, user=self.request.user)
        serializer.save(portfolio=portfolio)


# Extended UserSummaryViewSet with action methods
class UserSummaryViewSetExtended(UserSummaryViewSet):
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get user's total portfolio summary across all portfolios."""
        user = request.user
        portfolios = Portfolio.objects.filter(user=user)
        
        total_value = 0
        total_cost_basis = 0
        today_value = 0
        yesterday_value = 0
        
        today = timezone.now().date()
        yesterday = today - timedelta(days=1)
        
        for portfolio in portfolios:
            # Calculate portfolio value - get holdings manually
            holdings = self._get_portfolio_holdings(portfolio)
            
            for holding in holdings:
                if holding.get('current_value'):
                    total_value += holding['current_value']
                    total_cost_basis += holding.get('avg_cost_per_unit', 0) * holding.get('quantity', 0)
        
        total_gain_loss = total_value - total_cost_basis
        total_gain_loss_percent = (total_gain_loss / total_cost_basis * 100) if total_cost_basis > 0 else 0
        today_gain_loss = today_value - yesterday_value if yesterday_value > 0 else 0
        today_gain_loss_percent = (today_gain_loss / yesterday_value * 100) if yesterday_value > 0 else 0
        
        return Response({
            'total_value': total_value,
            'total_gain_loss': total_gain_loss,
            'total_gain_loss_percent': total_gain_loss_percent,
            'today_gain_loss': today_gain_loss,
            'today_gain_loss_percent': today_gain_loss_percent,
        })

    @action(detail=False, methods=['get'])
    def asset_allocation(self, request):
        """Get asset allocation percentages across all portfolios."""
        user = request.user
        portfolios = Portfolio.objects.filter(user=user)
        
        allocation = {
            'stocks': 0,
            'mutual_funds': 0,
            'gold': 0,
            'cash': 0,
        }
        
        total_value = 0
        
        for portfolio in portfolios:
            holdings = self._get_portfolio_holdings(portfolio)
            
            for holding in holdings:
                if holding.get('current_value'):
                    # Get asset type
                    try:
                        asset = Asset.objects.get(asset_id=holding['asset_id'])
                        value = holding['current_value']
                        total_value += value
                        
                        if asset.asset_type == 'stock':
                            allocation['stocks'] += value
                        elif asset.asset_type == 'mutual_fund':
                            allocation['mutual_funds'] += value
                        elif asset.asset_type in ['gold_physical', 'gold_etf']:
                            allocation['gold'] += value
                    except Asset.DoesNotExist:
                        continue
        
        # Convert to percentages
        if total_value > 0:
            for key in allocation:
                allocation[key] = (allocation[key] / total_value) * 100
        
        return Response(allocation)

