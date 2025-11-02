from rest_framework import serializers
from .models import User, Portfolio, Asset, Transaction, Dividend, AssetPriceHistory


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['user_id', 'email', 'full_name', 'is_filer', 'created_at']


class PortfolioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ['portfolio_id', 'user_id', 'name', 'description', 'strategy_type', 'created_at']
        read_only_fields = ['portfolio_id', 'user_id', 'created_at']


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = [
            'asset_id', 'symbol', 'name', 'asset_type', 'sector',
            'is_shariah_compliant', 'created_at'
        ]
        read_only_fields = ['asset_id', 'created_at']


class TransactionSerializer(serializers.ModelSerializer):
    asset_symbol = serializers.CharField(source='asset.symbol', read_only=True)
    asset_name = serializers.CharField(source='asset.name', read_only=True)

    class Meta:
        model = Transaction
        fields = [
            'transaction_id', 'portfolio_id', 'asset_id', 'asset_symbol', 'asset_name',
            'transaction_type', 'quantity', 'price_per_unit', 'transaction_date',
            'brokerage_fee', 'notes', 'created_at'
        ]
        read_only_fields = ['transaction_id', 'created_at']

    def create(self, validated_data):
        # Get portfolio from request context
        portfolio = validated_data['portfolio']
        return Transaction.objects.create(**validated_data)


class DividendSerializer(serializers.ModelSerializer):
    asset_symbol = serializers.CharField(source='asset.symbol', read_only=True)

    class Meta:
        model = Dividend
        fields = [
            'dividend_id', 'portfolio_id', 'asset_id', 'asset_symbol',
            'gross_amount', 'tax_withheld', 'net_amount', 'payment_date', 'created_at'
        ]
        read_only_fields = ['dividend_id', 'created_at']


class AssetPriceHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = AssetPriceHistory
        fields = [
            'price_id', 'asset_id', 'date', 'open', 'high', 'low', 'close', 'volume', 'created_at'
        ]
        read_only_fields = ['price_id', 'created_at']



