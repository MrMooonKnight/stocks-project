from django.contrib import admin
from .models import User, Portfolio, Asset, Transaction, Dividend, AssetPriceHistory


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['email', 'full_name', 'is_filer', 'created_at']
    search_fields = ['email', 'full_name', 'firebase_uid']
    list_filter = ['is_filer', 'created_at']


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'strategy_type', 'created_at']
    list_filter = ['strategy_type', 'created_at']
    search_fields = ['name', 'description', 'user__email']


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'name', 'asset_type', 'sector', 'is_shariah_compliant']
    list_filter = ['asset_type', 'sector', 'is_shariah_compliant']
    search_fields = ['symbol', 'name']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'portfolio', 'asset', 'transaction_type', 'quantity', 'price_per_unit', 'transaction_date']
    list_filter = ['transaction_type', 'transaction_date', 'asset__asset_type']
    search_fields = ['asset__symbol', 'asset__name', 'portfolio__name']
    date_hierarchy = 'transaction_date'


@admin.register(Dividend)
class DividendAdmin(admin.ModelAdmin):
    list_display = ['asset', 'portfolio', 'net_amount', 'payment_date']
    list_filter = ['payment_date']
    search_fields = ['asset__symbol', 'portfolio__name']
    date_hierarchy = 'payment_date'


@admin.register(AssetPriceHistory)
class AssetPriceHistoryAdmin(admin.ModelAdmin):
    list_display = ['asset', 'date', 'close', 'volume']
    list_filter = ['date', 'asset__asset_type']
    search_fields = ['asset__symbol']
    date_hierarchy = 'date'



