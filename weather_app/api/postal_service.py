"""
Postal code lookup service to convert postal codes to city names
"""
import requests
from typing import Dict, Optional


class PostalCodeService:
    """Service to convert postal codes to city information"""

    def __init__(self):
        # Using free postal code APIs
        self.zippopotam_url = "http://api.zippopotam.us"
        self.postalcode_api_url = "https://api.postalpincode.in"

    def get_city_from_postal_code(self,
                                  postal_code: str,
                                  country_code: str = "IN") -> Dict[str, str]:
        """
        Get city information from postal code
        
        Args:
            postal_code: The postal/ZIP code
            country_code: Country code (default: IN for India)
            
        Returns:
            Dict with city, state, and country information
            
        Raises:
            ValueError: If postal code not found
            requests.RequestException: If API request fails
        """

        if country_code.upper() == "IN":
            return self._get_indian_postal_code(postal_code)
        else:
            return self._get_international_postal_code(postal_code,
                                                       country_code)

    def _get_indian_postal_code(self, postal_code: str) -> Dict[str, str]:
        """Get Indian postal code information using Indian postal API"""
        url = f"{self.zippopotam_url}/pincode/{postal_code}"

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data['Status'] == 'Error':
                raise ValueError(
                    f"Indian postal code '{postal_code}' not found")

            post_office = data['PostOffice'][0]

            return {
                'city': post_office['District'],
                'state': post_office['State'],
                'country': 'India',
                'postal_code': postal_code
            }

        except requests.RequestException as e:
            # Fallback to zippopotam for Indian postal codes
            return self._get_international_postal_code(postal_code, "IN")

    def _get_international_postal_code(self, postal_code: str,
                                       country_code: str) -> Dict[str, str]:
        """Get postal code information using Zippopotam API"""
        url = f"{self.zippopotam_url}/{country_code.lower()}/{postal_code}"

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()

            if not data or 'places' not in data:
                raise ValueError(
                    f"Postal code '{postal_code}' not found in {country_code}")

            place = data['places'][0]

            return {
                'city': place['place name'],
                'state': place['state'],
                'country': data['country'],
                'postal_code': postal_code
            }

        except requests.RequestException as e:
            raise requests.RequestException(
                f"Postal code lookup failed: {str(e)}")

    def is_valid_postal_code(self,
                             postal_code: str,
                             country_code: str = "IN") -> bool:
        """
        Check if a postal code is valid
        
        Args:
            postal_code: The postal code to validate
            country_code: Country code (default: IN)
            
        Returns:
            True if valid, False otherwise
        """
        try:
            self.get_city_from_postal_code(postal_code, country_code)
            return True
        except (ValueError, requests.RequestException):
            return False
