"""Gộp danh sách khách của hai đại lý cho một đoàn trên iVIVU (đã phản biện và sửa lỗi)."""


def normalize_code(code):
    """Chuẩn hóa mã khách: bỏ khoảng trắng hai đầu và viết hoa."""
    return code.strip().upper()


def merge_guests(first, second):
    """Gộp hai danh sách mã khách đã chuẩn hóa, bỏ mã trùng, giữ thứ tự xuất hiện đầu tiên."""
    seen = set()
    result = []
    for source in (first, second):
        for raw_code in source:
            code = normalize_code(raw_code)
            if code not in seen:
                seen.add(code)
                result.append(code)
    return result


def count_shared(first, second):
    """Số khách duy nhất (sau chuẩn hóa) có mặt ở cả hai danh sách."""
    first_set = {normalize_code(code) for code in first}
    second_set = {normalize_code(code) for code in second}
    return sum(1 for code in first_set if code in second_set)


def summary(first, second):
    """Dòng tổng kết cho điều phối viên đoàn."""
    return f"Gộp: {len(merge_guests(first, second))} khách | Trùng giữa hai đại lý: {count_shared(first, second)}"


if __name__ == "__main__":
    first = ["KH07", "KH11", "KH20", "KH07"]
    second = ["KH11", "KH35", "KH20"]
    print(merge_guests(first, second))
    print(count_shared(first, second))
    print(summary(first, second))
