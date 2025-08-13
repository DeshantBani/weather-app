"""
Input validation utilities
"""
import re
from typing import Optional, Tuple


class InputValidator:
    """Utility class for validating user inputs"""

    @staticmethod
    def validate_city_name(city_name: str) -> Tuple[bool, Optional[str]]:
        """
        Validate city name input
        
        Args:
            city_name: City name to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not city_name or not city_name.strip():
            return False, "City name cannot be empty"

        city_name = city_name.strip()

        # Check length
        if len(city_name) < 2:
            return False, "City name must be at least 2 characters long"

        if len(city_name) > 100:
            return False, "City name cannot exceed 100 characters"

        # Check for valid characters (letters, spaces, hyphens, apostrophes)
        if not re.match(r"^[a-zA-Z\s\-'\.]+$", city_name):
            return False, "City name can only contain letters, spaces, hyphens, and apostrophes"

        return True, None

    @staticmethod
    def validate_country_code(country_code: str) -> Tuple[bool, Optional[str]]:
        """
        Validate country code input
        
        Args:
            country_code: Country code to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not country_code:
            return True, None  # Optional field

        country_code = country_code.upper().strip()

        # Must be 2 characters
        if len(country_code) != 2:
            return False, "Country code must be exactly 2 characters"

        # Must be alphabetic
        if not country_code.isalpha():
            return False, "Country code must contain only alphabetic characters"

        # List of common valid country codes
        valid_codes = {
            'AD', 'AE', 'AF', 'AG', 'AI', 'AL', 'AM', 'AO', 'AQ', 'AR', 'AS',
            'AT', 'AU', 'AW', 'AX', 'AZ', 'BA', 'BB', 'BD', 'BE', 'BF', 'BG',
            'BH', 'BI', 'BJ', 'BL', 'BM', 'BN', 'BO', 'BQ', 'BR', 'BS', 'BT',
            'BV', 'BW', 'BY', 'BZ', 'CA', 'CC', 'CD', 'CF', 'CG', 'CH', 'CI',
            'CK', 'CL', 'CM', 'CN', 'CO', 'CR', 'CU', 'CV', 'CW', 'CX', 'CY',
            'CZ', 'DE', 'DJ', 'DK', 'DM', 'DO', 'DZ', 'EC', 'EE', 'EG', 'EH',
            'ER', 'ES', 'ET', 'FI', 'FJ', 'FK', 'FM', 'FO', 'FR', 'GA', 'GB',
            'GD', 'GE', 'GF', 'GG', 'GH', 'GI', 'GL', 'GM', 'GN', 'GP', 'GQ',
            'GR', 'GS', 'GT', 'GU', 'GW', 'GY', 'HK', 'HM', 'HN', 'HR', 'HT',
            'HU', 'ID', 'IE', 'IL', 'IM', 'IN', 'IO', 'IQ', 'IR', 'IS', 'IT',
            'JE', 'JM', 'JO', 'JP', 'KE', 'KG', 'KH', 'KI', 'KM', 'KN', 'KP',
            'KR', 'KW', 'KY', 'KZ', 'LA', 'LB', 'LC', 'LI', 'LK', 'LR', 'LS',
            'LT', 'LU', 'LV', 'LY', 'MA', 'MC', 'MD', 'ME', 'MF', 'MG', 'MH',
            'MK', 'ML', 'MM', 'MN', 'MO', 'MP', 'MQ', 'MR', 'MS', 'MT', 'MU',
            'MV', 'MW', 'MX', 'MY', 'MZ', 'NA', 'NC', 'NE', 'NF', 'NG', 'NI',
            'NL', 'NO', 'NP', 'NR', 'NU', 'NZ', 'OM', 'PA', 'PE', 'PF', 'PG',
            'PH', 'PK', 'PL', 'PM', 'PN', 'PR', 'PS', 'PT', 'PW', 'PY', 'QA',
            'RE', 'RO', 'RS', 'RU', 'RW', 'SA', 'SB', 'SC', 'SD', 'SE', 'SG',
            'SH', 'SI', 'SJ', 'SK', 'SL', 'SM', 'SN', 'SO', 'SR', 'SS', 'ST',
            'SV', 'SX', 'SY', 'SZ', 'TC', 'TD', 'TF', 'TG', 'TH', 'TJ', 'TK',
            'TL', 'TM', 'TN', 'TO', 'TR', 'TT', 'TV', 'TW', 'TZ', 'UA', 'UG',
            'UM', 'US', 'UY', 'UZ', 'VA', 'VC', 'VE', 'VG', 'VI', 'VN', 'VU',
            'WF', 'WS', 'YE', 'YT', 'ZA', 'ZM', 'ZW'
        }

        if country_code not in valid_codes:
            return False, f"Invalid country code: {country_code}"

        return True, None

    @staticmethod
    def validate_coordinates(latitude: float,
                             longitude: float) -> Tuple[bool, Optional[str]]:
        """
        Validate latitude and longitude coordinates
        
        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Validate latitude range
        if not (-90 <= latitude <= 90):
            return False, f"Latitude must be between -90 and 90 degrees, got {latitude}"

        # Validate longitude range
        if not (-180 <= longitude <= 180):
            return False, f"Longitude must be between -180 and 180 degrees, got {longitude}"

        return True, None

    @staticmethod
    def sanitize_input(input_str: str) -> str:
        """
        Sanitize user input by removing potentially harmful characters
        
        Args:
            input_str: Input string to sanitize
            
        Returns:
            Sanitized string
        """
        if not input_str:
            return ""

        # Remove leading/trailing whitespace
        sanitized = input_str.strip()

        # Remove control characters
        sanitized = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', sanitized)

        # Limit length to prevent DoS
        if len(sanitized) > 200:
            sanitized = sanitized[:200]

        return sanitized
