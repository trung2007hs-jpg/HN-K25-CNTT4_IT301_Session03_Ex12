"""Tóm tắt chuỗi trạng thái giao dịch tự động (nạp tiền điện thoại định kỳ) trên ví MoMo."""


def clean(status):
    """Có sẵn. Chuẩn hóa trạng thái: bỏ khoảng trắng hai đầu, đổi sang chữ in hoa."""
    return status.strip().upper()


def compress(statuses):
    """List các cặp (trạng thái đã chuẩn hóa, số lần liên tiếp)."""
    if not statuses:
        return []
    current_status = clean(statuses[0])
    compressed_rest = compress(statuses[1:])
    if compressed_rest and compressed_rest[0][0] == current_status:
        result = compressed_rest.copy()
        status, count = result[0]
        result[0] = (status, count + 1)
        return result
    return [(current_status, 1)] + compressed_rest


def longest_fail_streak(statuses):
    """Số lần FAIL liên tiếp dài nhất; không có FAIL trả về 0."""
    longest = 0
    current = 0
    for status in statuses:
        if clean(status) == "FAIL":
            current += 1
            if current > longest:
                longest = current
        else:
            current = 0
    return longest


def summary(statuses):
    """Dòng tóm tắt cho người dùng; list rỗng trả về "Chưa có giao dịch".""" 
    if not statuses:
        return "Chưa có giao dịch"
    groups = compress(statuses)
    result = ", ".join(
        f"{status} x{count}" for status, count in groups
    )
    fail_streak = longest_fail_streak(statuses)
    if fail_streak >= 3:
        result += (
            f" | Cảnh báo: {fail_streak} lần thất bại liên tiếp"
        )
    return result


if __name__ == "__main__":
    print(summary(["OK", "OK", "FAIL", "OK"]))
    print(summary(["ok ", " OK", "Ok"]))
    print(summary(["OK", "FAIL", "fail", "FAIL ", "OK", "FAIL"]))
    print(summary(["PENDING"]))
    print(summary([]))
    print("FAIL dài nhất:", longest_fail_streak(["FAIL", "OK", "FAIL", "FAIL"]))
