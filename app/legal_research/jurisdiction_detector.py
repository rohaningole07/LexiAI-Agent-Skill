import re
from typing import Optional

from app.schemas.legal_research import JurisdictionInfo


class JurisdictionDetector:
    """
    Detect explicitly mentioned jurisdictions in legal research questions.

    Detection provides suggestions only. It does not determine
    which country's law legally applies to a dispute or contract.
    """

    JURISDICTIONS = {
        "USA": {
            "country": "United States",
            "aliases": ["USA", "US", "United States", "U.S."],
            "regions": {
                "California": ["California", "CA"],
                "New York": ["New York", "NY"],
                "Texas": ["Texas", "TX"],
                "Florida": ["Florida", "FL"],
                "Delaware": ["Delaware", "DE"],
            },
        },
        "UK": {
            "country": "United Kingdom",
            "aliases": ["UK", "United Kingdom", "Britain"],
            "regions": {
                "England and Wales": ["England and Wales", "England", "Wales"],
                "Scotland": ["Scotland"],
                "Northern Ireland": ["Northern Ireland"],
            },
        },
        "EU": {
            "country": "European Union",
            "aliases": ["European Union", "EU"],
            "regions": {},
        },
        "INDIA": {
            "country": "India",
            "aliases": ["India", "Indian"],
            "regions": {
                "Maharashtra": ["Maharashtra"],
                "Delhi": ["Delhi"],
                "Karnataka": ["Karnataka"],
                "Tamil Nadu": ["Tamil Nadu"],
                "Telangana": ["Telangana"],
                "Gujarat": ["Gujarat"],
            },
        },
        "CANADA": {
            "country": "Canada",
            "aliases": ["Canada", "Canadian"],
            "regions": {
                "Ontario": ["Ontario"],
                "British Columbia": ["British Columbia", "BC"],
                "Quebec": ["Quebec"],
                "Alberta": ["Alberta"],
            },
        },
        "AUSTRALIA": {
            "country": "Australia",
            "aliases": ["Australia", "Australian"],
            "regions": {
                "New South Wales": ["New South Wales", "NSW"],
                "Victoria": ["Victoria"],
                "Queensland": ["Queensland"],
                "Western Australia": ["Western Australia"],
            },
        },
    }

    def detect(
        self,
        question: str,
        explicit_country: Optional[str] = None,
        explicit_region: Optional[str] = None,
    ) -> Optional[JurisdictionInfo]:

        if not question or not question.strip():
            raise ValueError("Research question cannot be empty.")

        # Explicit user-provided jurisdiction takes priority.
        if explicit_country:

            country = self._resolve_country(explicit_country)

            if not country:
                raise ValueError(
                    f"Unsupported jurisdiction: {explicit_country}"
                )

            region = None

            if explicit_region:
                region = self._resolve_region(
                    country,
                    explicit_region
                )

                if region is None:
                    raise ValueError(
                        f"Unsupported region '{explicit_region}' "
                        f"for {country['country']}."
                    )

            code = next(
                (
                    code
                    for code, data in self.JURISDICTIONS.items()
                    if data == country
                ),
                None,
            )

            return JurisdictionInfo(
                country=country["country"],
                region=region,
                jurisdiction_code=code,
                description="Explicitly provided by the user.",
            )

        # Detect all explicitly mentioned regions.
        matched_regions = []

        for code, data in self.JURISDICTIONS.items():

            for region, aliases in data["regions"].items():

                if self._contains_alias(question, aliases):
                    matched_regions.append(
                        (code, data, region)
                    )

        # Detect all explicitly mentioned countries.
        matched_countries = []

        for code, data in self.JURISDICTIONS.items():

            if self._contains_alias(question, data["aliases"]):
                matched_countries.append((code, data))

        # Multiple regions are ambiguous.
        if len(matched_regions) > 1:
            return None

        # A region and a separately mentioned country must agree.
        if matched_regions:

            region_code, region_data, region = matched_regions[0]

            if any(
                code != region_code
                for code, _ in matched_countries
            ):
                return None

            return JurisdictionInfo(
                country=region_data["country"],
                region=region,
                jurisdiction_code=region_code,
                description="Detected from an explicitly mentioned region.",
            )

        # Multiple countries are ambiguous.
        if len(matched_countries) > 1:
            return None

        if len(matched_countries) == 1:

            code, data = matched_countries[0]

            return JurisdictionInfo(
                country=data["country"],
                jurisdiction_code=code,
                description="Detected from an explicitly mentioned country.",
            )

        return None
    @staticmethod
    def _contains_alias(
        text: str,
        aliases: list
    ) -> bool:

        for alias in aliases:

            pattern = (
                r"(?<!\w)"
                + re.escape(alias)
                + r"(?!\w)"
            )

            if re.search(pattern, text, re.IGNORECASE):
                return True

        return False
    @staticmethod
    def _resolve_region(
        country: dict,
        value: str
    ) -> Optional[str]:

        normalized_value = value.strip().casefold()

        for region, aliases in country["regions"].items():

            if normalized_value == region.casefold():
                return region

            if any(
                normalized_value == alias.casefold()
                for alias in aliases
            ):
                return region

        return None

    def _resolve_country(self, value: str) -> Optional[dict]:

        normalized_value = value.strip().casefold()

        for data in self.JURISDICTIONS.values():

            if normalized_value == data["country"].casefold():
                return data

            if any(
                normalized_value == alias.casefold()
                for alias in data["aliases"]
            ):
                return data

        return None


# Shared detector instance
jurisdiction_detector = JurisdictionDetector()
