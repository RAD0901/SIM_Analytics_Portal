"""
Standard Rates Service
Handles business logic for managing provider standard rates
"""

import logging
from decimal import Decimal
from typing import Dict, Optional

from app.models import StandardRate, ProviderType, User
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class StandardRatesService:
    """Service for managing standard rates"""

    def __init__(self, db: Session):
        self.db = db

    def get_rate_by_provider(self, provider: ProviderType) -> Optional[Decimal]:
        """
        Get the current standard rate for a provider
        
        Args:
            provider: The provider enum
            
        Returns:
            The monthly rate as Decimal, or None if not found
        """
        rate = self.db.query(StandardRate).filter(
            StandardRate.provider == provider,
            StandardRate.is_deleted == False
        ).first()
        
        return Decimal(str(rate.monthly_rate)) if rate else None

    def get_all_rates(self) -> Dict[str, Decimal]:
        """
        Get all current standard rates as a dictionary
        
        Returns:
            Dictionary mapping provider names to their rates
        """
        rates = self.db.query(StandardRate).filter(
            StandardRate.is_deleted == False
        ).all()
        
        return {rate.provider.value: Decimal(str(rate.monthly_rate)) for rate in rates}

    def initialize_default_rates(self, admin_user: User) -> None:
        """
        Initialize default rates from the CSV data if no rates exist
        
        Args:
            admin_user: Admin user to attribute the creation to
        """
        # Check if any rates already exist
        existing_rates = self.db.query(StandardRate).filter(
            StandardRate.is_deleted == False
        ).count()
        
        if existing_rates > 0:
            logger.info("Standard rates already exist, skipping initialization")
            return

        # Default rates from CSV
        default_rates = {
            ProviderType.MTN: Decimal("3.80"),
            ProviderType.VODACOM: Decimal("4.26"),
            # Note: VODAFONE is in CSV but not in current ProviderType enum
            # We'll need to add it if required
        }

        for provider, rate in default_rates.items():
            new_rate = StandardRate(
                provider=provider,
                monthly_rate=rate,
                notes="Initial rate from standard rates CSV",
                updated_by=admin_user.id
            )
            self.db.add(new_rate)

        self.db.commit()
        logger.info(f"Initialized {len(default_rates)} default standard rates")

    def calculate_potential_savings(self, provider: ProviderType, sim_count: int) -> Decimal:
        """
        Calculate potential monthly savings for a provider
        
        Args:
            provider: The provider enum
            sim_count: Number of SIMs that could be cancelled
            
        Returns:
            Potential monthly savings as Decimal
        """
        rate = self.get_rate_by_provider(provider)
        if not rate:
            logger.warning(f"No standard rate found for provider {provider.value}, using 0")
            return Decimal("0.00")
        
        return rate * sim_count
