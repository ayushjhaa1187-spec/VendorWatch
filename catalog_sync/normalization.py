import re
from typing import Dict, Any, Optional

class BearingNormalizer:
    def normalize(self, raw_attributes: Dict[str, str]) -> Dict[str, Any]:
        normalized = {}

        field_map = {
            'inner_diameter_mm': ['inner diameter', 'inside diameter', 'bore', 'id', 'ø inner'],
            'outer_diameter_mm': ['outer diameter', 'outside diameter', 'od', 'ø outer'],
            'width_mm': ['width', 'thickness', 'w'],
            'material_type': ['material', 'materials', 'mat'],
            'seal_type': ['seal', 'seals', 'shield', 'shields', 'enclosure', 'closure'],
            'load_rating_dynamic': ['dynamic load', 'basic dynamic load rating', 'cr'],
            'load_rating_static': ['static load', 'basic static load rating', 'cor'],
            'clearance': ['clearance', 'radial internal clearance']
        }

        for key, value in raw_attributes.items():
            if not value:
                continue

            key_clean = key.strip()
            key_lower = key_clean.lower()

            matched_canonical = None

            # 1. Special Case Sensitivity
            if key_clean == 'D':
                matched_canonical = 'outer_diameter_mm'
            elif key_clean == 'd':
                matched_canonical = 'inner_diameter_mm'
            elif key_clean == 'B':
                matched_canonical = 'width_mm'
            else:
                # 2. Standard Logic (Exact Match)
                for canonical, aliases in field_map.items():
                    if key_lower in aliases:
                        matched_canonical = canonical
                        break

                # 3. Substring check with word boundaries
                if not matched_canonical:
                    for canonical, aliases in field_map.items():
                        for alias in aliases:
                            if len(alias) < 2 and alias != key_lower:
                                continue

                            # Use regex for word boundary check to avoid "od" in "model"
                            # Escape alias just in case
                            pattern = r'\b' + re.escape(alias) + r'\b'
                            if re.search(pattern, key_lower):
                                matched_canonical = canonical
                                break
                        if matched_canonical:
                            break

            if matched_canonical:
                if matched_canonical not in normalized:
                    if matched_canonical.endswith('_mm'):
                        val = self._extract_mm(str(value))
                        if val is not None:
                            normalized[matched_canonical] = val
                    elif matched_canonical.startswith('load_rating'):
                        normalized[matched_canonical] = str(value).strip()
                    else:
                        normalized[matched_canonical] = str(value).strip()

        return normalized

    def _extract_mm(self, value: str) -> Optional[float]:
        if not value:
            return None

        value = value.replace(',', '.')

        match = re.search(r'([\d\.]+)\s*(mm|in|inch|")', value.lower())
        if match:
            try:
                num = float(match.group(1))
                unit = match.group(2)
                if unit in ['in', 'inch', '"']:
                    return round(num * 25.4, 3)
                return num
            except ValueError:
                return None

        match = re.search(r'([\d\.]+)', value)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                return None
        return None
