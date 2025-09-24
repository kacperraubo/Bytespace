def b_to_mb_converter(bytes: int) -> int:
    return round(bytes / (1024 * 1024), 4)


def mb_to_gb_converter(megabytes: int) -> int:
    return round(megabytes / 1024, 1)
