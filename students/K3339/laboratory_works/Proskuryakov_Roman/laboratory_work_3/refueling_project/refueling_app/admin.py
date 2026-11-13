from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from .models import (
    FuelReference, Companies, ProducedFuel, GasStation, User,
    SoldFuel, FuelPrices, Clients, ClientCards, Sales
)


# ---------- Inlines ----------
class ProducedFuelInline(admin.TabularInline):
    model = ProducedFuel
    extra = 0
    fk_name = 'id_kind_fuel'
    fields = ('id_company',)
    raw_id_fields = ('id_company',)


class ProducedFuelCompanyInline(admin.TabularInline):
    model = ProducedFuel
    extra = 0
    fk_name = 'id_company'
    fields = ('id_kind_fuel',)
    raw_id_fields = ('id_kind_fuel',)


class GasStationInline(admin.TabularInline):
    model = GasStation
    extra = 0
    fk_name = 'id_company'
    fields = ('station_address',)
    raw_id_fields = ()


class SoldFuelInline(admin.TabularInline):
    model = SoldFuel
    extra = 0
    fk_name = 'id_produced_fuel'
    fields = ('id_station',)
    raw_id_fields = ('id_station',)


class FuelPricesInline(admin.TabularInline):
    model = FuelPrices
    extra = 0
    fk_name = 'id_sold_fuel'
    fields = ('start_time', 'end_time', 'per_liter')
    readonly_fields = ('start_time',)  # можно запретить редактирование, если нужно


class SalesInline(admin.TabularInline):
    model = Sales
    extra = 0
    fk_name = 'id_card'
    fields = ('id_fuel_price', 'sale_date', 'sold_liters_volume', 'amount_paid')
    raw_id_fields = ('id_fuel_price',)


class SoldFuelStationInline(admin.TabularInline):
    model = SoldFuel
    extra = 0
    fk_name = 'id_station'
    fields = ('id_produced_fuel',)
    raw_id_fields = ('id_produced_fuel',)


class UserInline(admin.TabularInline):
    model = User
    extra = 0
    fk_name = 'id_station'
    fields = ('username', 'email', 'first_name', 'last_name')
    readonly_fields = ('username',)


class ClientCardsInline(admin.TabularInline):
    model = ClientCards
    extra = 0
    fk_name = 'id_company'
    fields = ('id_client', 'start_date', 'end_date', 'balance', 'discount_percent', 'discount_rub')
    raw_id_fields = ('id_client',)


class SalesFuelPriceInline(admin.TabularInline):
    model = Sales
    extra = 0
    fk_name = 'id_fuel_price'
    fields = ('id_card', 'sale_date', 'sold_liters_volume', 'amount_paid')
    raw_id_fields = ('id_card',)


# ---------- ModelAdmins ----------
@admin.register(FuelReference)
class FuelReferenceAdmin(admin.ModelAdmin):
    list_display = ('id_kind_fuel', 'title', 'brand', 'season', 'density', 'burning_temp', 'percent_sulfur', 'min_usage_temp')
    list_filter = ('season', 'brand')
    search_fields = ('title', 'brand')
    ordering = ('title',)
    inlines = [ProducedFuelInline]


@admin.register(Companies)
class CompaniesAdmin(admin.ModelAdmin):
    list_display = ('id_company', 'company_title', 'type_company', 'legal_address')
    list_filter = ('type_company',)
    search_fields = ('company_title', 'legal_address')
    ordering = ('company_title',)
    inlines = [ProducedFuelCompanyInline, GasStationInline, ClientCardsInline]


@admin.register(ProducedFuel)
class ProducedFuelAdmin(admin.ModelAdmin):
    list_display = ('id_produced_fuel', 'id_kind_fuel', 'id_company')
    list_filter = ('id_kind_fuel', 'id_company')
    raw_id_fields = ('id_kind_fuel', 'id_company')
    search_fields = ('id_kind_fuel__title', 'id_company__company_title')
    inlines = [SoldFuelInline]


@admin.register(GasStation)
class GasStationAdmin(admin.ModelAdmin):
    list_display = ('id_station', 'id_company', 'station_address')
    list_filter = ('id_company',)
    search_fields = ('station_address', 'id_company__company_title')
    raw_id_fields = ('id_company',)
    inlines = [UserInline, SoldFuelStationInline]


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ('username', 'email', 'first_name', 'last_name', 'id_station', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'id_station')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('username',)
    raw_id_fields = ('id_station',)
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email', 'id_station')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'id_station'),
        }),
    )


@admin.register(SoldFuel)
class SoldFuelAdmin(admin.ModelAdmin):
    list_display = ('id_sold_fuel', 'id_produced_fuel', 'id_station')
    list_filter = ('id_produced_fuel', 'id_station')
    raw_id_fields = ('id_produced_fuel', 'id_station')
    search_fields = ('id_produced_fuel__id_kind_fuel__title', 'id_station__station_address')
    inlines = [FuelPricesInline]


@admin.register(FuelPrices)
class FuelPricesAdmin(admin.ModelAdmin):
    list_display = ('id_fuel_price', 'id_sold_fuel', 'per_liter', 'start_time', 'end_time', 'is_active')
    list_filter = ('start_time', 'end_time', 'id_sold_fuel')
    search_fields = ('id_sold_fuel__id_produced_fuel__id_kind_fuel__title',)
    raw_id_fields = ('id_sold_fuel',)
    readonly_fields = ('is_active',)
    fields = ('id_sold_fuel', 'per_liter', 'start_time', 'end_time', 'is_active')
    inlines = [SalesFuelPriceInline]

    def is_active(self, obj):
        from django.utils import timezone
        now = timezone.now()
        return obj.start_time <= now and (obj.end_time is None or obj.end_time > now)
    is_active.boolean = True
    is_active.short_description = _('Active')


@admin.register(Clients)
class ClientsAdmin(admin.ModelAdmin):
    list_display = ('id_client', 'surname', 'name', 'patronymic', 'phone_number', 'address')
    search_fields = ('surname', 'name', 'patronymic', 'phone_number')
    ordering = ('surname', 'name')


@admin.register(ClientCards)
class ClientCardsAdmin(admin.ModelAdmin):
    list_display = ('id_card', 'id_client', 'id_company', 'start_date', 'end_date', 'balance', 'discount_percent', 'discount_rub', 'is_active')
    list_filter = ('start_date', 'end_date', 'id_company')
    search_fields = ('id_client__surname', 'id_client__name', 'id_client__phone_number')
    raw_id_fields = ('id_client', 'id_company')
    readonly_fields = ('is_active',)
    fields = ('id_client', 'id_company', 'start_date', 'end_date', 'balance', 'discount_percent', 'discount_rub', 'is_active')
    inlines = [SalesInline]

    def is_active(self, obj):
        from django.utils import timezone
        now = timezone.now().date()
        return obj.start_date <= now and (obj.end_date is None or obj.end_date > now)
    is_active.boolean = True
    is_active.short_description = _('Active')


@admin.register(Sales)
class SalesAdmin(admin.ModelAdmin):
    list_display = ('id_sales', 'id_fuel_price', 'id_card', 'sale_date', 'sold_liters_volume', 'amount_paid')
    list_filter = ('sale_date', 'id_fuel_price', 'id_card')
    search_fields = ('id_card__id_client__surname', 'id_card__id_client__name')
    raw_id_fields = ('id_fuel_price', 'id_card')
    date_hierarchy = 'sale_date'
    ordering = ('-sale_date',)