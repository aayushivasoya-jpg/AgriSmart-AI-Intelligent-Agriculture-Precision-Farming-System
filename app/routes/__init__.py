from .auth import auth_bp
from .crop import crop_bp
from .yield_pred import yield_bp
from .disease import disease_bp
from .fertilizer import fertilizer_bp
from .weather import weather_bp
from .irrigation import irrigation_bp
from .assistant import assistant_bp
from .analytics import analytics_bp
from .admin import admin_bp
from .iot import iot_bp
from .pest_risk import pest_risk_bp
from .market import market_bp
from .profit import profit_bp
from .satellite import satellite_bp
from .farms import farms_bp
from .schemes import schemes_bp
from .notifications import notifications_bp
from .expert import expert_bp
from .reports import reports_bp

ALL_BLUEPRINTS = [
    auth_bp,
    crop_bp,
    yield_bp,
    disease_bp,
    fertilizer_bp,
    weather_bp,
    irrigation_bp,
    assistant_bp,
    analytics_bp,
    admin_bp,
    iot_bp,
    pest_risk_bp,
    market_bp,
    profit_bp,
    satellite_bp,
    farms_bp,
    schemes_bp,
    notifications_bp,
    expert_bp,
    reports_bp,
]
