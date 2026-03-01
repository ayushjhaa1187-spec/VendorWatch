from catalog_sync.normalization import BearingNormalizer

def test_normalization():
    normalizer = BearingNormalizer()

    test_cases = [
        (
            {"Bore": "25 mm", "OD": "52mm", "Width": "15mm"},
            {"inner_diameter_mm": 25.0, "outer_diameter_mm": 52.0, "width_mm": 15.0}
        ),
        (
            {"ID": "1 inch", "Outer Diameter": "2 inch", "Thickness": "0.5\""},
            {"inner_diameter_mm": 25.4, "outer_diameter_mm": 50.8, "width_mm": 12.7}
        ),
        (
            {"d": "10", "D": "30", "B": "9"},
            {"inner_diameter_mm": 10.0, "outer_diameter_mm": 30.0, "width_mm": 9.0}
        ),
        (
            {"Material": "Chrome Steel", "Seals": "2RS"},
            {"material_type": "Chrome Steel", "seal_type": "2RS"}
        )
    ]

    for i, (input_data, expected) in enumerate(test_cases):
        result = normalizer.normalize(input_data)
        print(f"Test Case {i+1}:")
        print(f"  Input: {input_data}")
        print(f"  Result: {result}")

        # Check if all expected keys are in result and match
        success = True
        for k, v in expected.items():
            if k not in result:
                print(f"  FAILED: Missing key {k}")
                success = False
            elif result[k] != v:
                print(f"  FAILED: Key {k} expected {v}, got {result[k]}")
                success = False

        if success:
            print("  PASSED")
        else:
            print("  FAILED")


def test_extract_mm_errors():
    normalizer = BearingNormalizer()
    print("\n--- Testing _extract_mm error handling ---")

    error_cases = [
        ". mm",
        "..",
        "...",
        ". in",
        " . ",
        "abc mm" # Doesn't match regex, but good to test
    ]

    success = True
    for case in error_cases:
        result = normalizer._extract_mm(case)
        print(f"  Input: '{case}' -> Result: {result}")
        if result is not None:
            print(f"  FAILED: Expected None, got {result}")
            success = False

    if success:
        print("  PASSED: Error handling works correctly")
    else:
        print("  FAILED: Error handling tests failed")


if __name__ == "__main__":
    test_normalization()
    test_extract_mm_errors()
