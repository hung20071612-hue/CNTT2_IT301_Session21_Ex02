# Phản biện mã do AI viết: gộp danh sách khách của hai đại lý

## 1. Bộ dữ liệu thử

| STT | Dữ liệu | Kết quả đúng (dự đoán trước) | Kết quả mã AI | Lỗi nào lộ ra | Sau khi sửa |
|---|---|---|---|---|---|
| 1 | `merge_guests([' kh11 '], ['KH11'])` | `['KH11']` | `[' kh11 ', 'KH11']` | Lỗi 1 (không chuẩn hóa khoảng trắng/hoa thường) | `['KH11']` |
| 2 | `merge_guests(['kh07', 'KH07 ', ' kh07'], ['KH20'])` | `['KH07', 'KH20']` | `['kh07', 'KH07 ', ' kh07', 'KH20']` | Lỗi 1 | `['KH07', 'KH20']` |
| 3 | `count_shared([' kh11'], ['KH11 '])` | `1` | `0` | Lỗi 1 | `1` |
| 4 | `count_shared(['KH11', 'KH11'], ['KH11'])` | `1` | `2` | Lỗi 2 (đếm lặp mã trùng) | `1` |
| 5 | `count_shared(['kh11', ' KH11 ', 'KH20'], ['KH11', 'KH11'])` | `1` | `0` | Lỗi 1 (và tiềm ẩn Lỗi 2 khi đã chuẩn hóa) | `1` |
| 6 | `merge_guests(['KH07', 'KH11', 'KH07'], ['KH11', 'KH35'])` | `['KH07', 'KH11', 'KH35']` | `['KH07', 'KH11', 'KH35']` | Không lộ lỗi | `['KH07', 'KH11', 'KH35']` |
| 7 | `summary(['kh07', 'KH07', ' KH11 '], ['kh11', 'KH35'])` | `Gộp: 3 khách \| Trùng giữa hai đại lý: 1` | `Gộp: 5 khách \| Trùng giữa hai đại lý: 0` | Lỗi 1 (cả hai hàm) | `Gộp: 3 khách \| Trùng giữa hai đại lý: 1` |
| 8 | `merge_guests` với `n = 8.000` mã/danh sách (không trùng nội bộ, 4.000 mã chung) | Xong rất nhanh (< 2 s) | `2.027,81 ms` (tăng ~4 lần khi `n` gấp đôi) | Lỗi 3 (hiệu năng $O(n^2)$) | `10,51 ms` |

## 2. Phân tích từng lỗi

### Lỗi 1
- **Dòng lệnh gây lỗi:** dòng 7–9 trong `merge_guests` (`for code in first + second:` / `if code not in result:` / `result.append(code)`) và dòng 16–17 trong `count_shared` (`for code in first:` / `if code in second:`).
- **Nguyên nhân:** so sánh và lưu nguyên chuỗi gốc, không gọi `.strip().upper()` nên `" kh11"`, `"kh11"` và `"KH11"` bị coi là các khách khác nhau.
- **Dữ liệu ngắn nhất làm lộ lỗi:** `merge_guests([' kh11'], ['KH11'])` (ra 2 phần tử thay vì `['KH11']`) hoặc `count_shared([' kh11'], ['KH11 '])` (ra `0` thay vì `1`).

### Lỗi 2
- **Dòng lệnh gây lỗi:** dòng 16–18 trong `count_shared` (`for code in first:` / `if code in second:` / `count += 1`).
- **Nguyên nhân:** không khử trùng lặp mã trong `first` trước khi đếm, nên nếu đại lý 1 chép lặp một mã có ở đại lý 2 thì biến `count` bị cộng nhiều lần.
- **Dữ liệu ngắn nhất làm lộ lỗi:** `count_shared(['KH11', 'KH11'], ['KH11'])` (ra `2` thay vì `1`).

### Lỗi 3 (hiệu năng)
- **Dòng lệnh gây lỗi:** dòng 8 (`if code not in result:`, `result` là `list`) và dòng 17 (`if code in second:`, `second` là `list`).
- **Nguyên nhân:** toán tử `in` trên `list` duyệt tuyến tính từ đầu đến cuối, tốn tối đa $m$ phép so sánh khi list có $m$ phần tử ($O(m)$). Đặt trong vòng lặp qua $2n$ phần tử khiến tổng số phép so sánh là $0 + 1 + \dots + (2n - 1) \approx 2n^2 \implies O(n^2)$; tương tự `count_shared` cũng $O(n^2)$. Thay bằng `set` (bảng băm) cho tra cứu trung bình $O(1)$ đưa cả hai hàm về $O(n)$.
- **Dữ liệu ngắn nhất làm lộ lỗi:** `n = 8.000` mã mỗi danh sách (mã duy nhất) khiến `merge_guests` mất `2.027,81 ms` và khi tăng gấp đôi từ `2.000` → `4.000` → `8.000`, thời gian tăng gấp ~`4 lần` (đặc trưng $O(n^2)$).

## 3. Số đo timeit (phiên bản Python, máy đo: Python 3.10.16, Linux-4.19.0-gvisor-x86_64)

Đo hàm `merge_guests` với dữ liệu xấu nhất (mỗi danh sách gồm `n` mã phân biệt, 50% giao nhau giữa hai danh sách):

| Số mã mỗi danh sách | Mã AI (ms) | Tỉ lệ so với dòng trên | Sau khi sửa (ms) | Tỉ lệ so với dòng trên |
|---|---|---|---|---|
| 2.000 | 121,49 | — | 1,80 | — |
| 4.000 | 529,45 | 4,36x | 4,67 | 2,59x |
| 8.000 | 2.027,81 | 3,83x | 10,51 | 2,25x |
| 60.000 | ~114.065 (ước lượng, ~114,1 s) | ~56,25x | 93,54 (đo thật) | 8,90x |

- Khi `n` gấp đôi, thời gian mã AI tăng ~`3,83x–4,36x` (khớp $O(n^2)$); ước lượng `60.000` từ mốc `8.000`: $2.027{,}81 \times (60.000 / 8.000)^2 \approx 114.065\text{ ms}$ (~114,1 s, vượt xa ngưỡng 2 s).
- Sau khi sửa bằng `set`, thời gian tăng gần tuyến tính (~`2,25x–2,59x` khi gấp đôi, `8,90x` khi tăng 7,5 lần từ 8.000 lên 60.000), chỉ mất `93,54 ms` ở `n = 60.000`.
- Đo thêm `count_shared` ở `n = 60.000`: bản sửa mất `98,55 ms` (< 2 s); bản AI ở `n = 8.000` đã mất `845,66 ms` (ước lượng ở `60.000` khoảng ~47,6 s).

*(Lưu ý: số đo lấy trên môi trường Python 3.10.16 gVisor Linux; nếu chạy lại trên máy cá nhân có thể thay đổi con số tuyệt đối nhưng tỉ lệ tăng trưởng ~4x và ~2x giữ nguyên.)*

## 4. Đánh giá lời giải thích của AI

- **"Toán tử `in` của Python được tối ưu sẵn nên tra rất nhanh."** → **Sai ngữ cảnh.** `in` trên `list` được viết bằng C nên nhanh hơn vòng lặp Python thuần ở quy mô nhỏ, nhưng độ phức tạp vẫn là $O(m)$ do phải duyệt tuyến tính. Chỉ `in` trên `set`/`dict` mới đạt trung bình $O(1)$.
- **"Mỗi hàm chỉ có một vòng lặp, vì vậy độ phức tạp là O(n)."** → **Sai.** Phép `code not in result` (và `code in second`) ẩn thêm một vòng lặp duyệt `list` bên trong, nên cả hai hàm thực tế là $O(n^2)$ chứ không phải $O(n)$.
- **"Mã khách do hệ thống sinh nên luôn đúng định dạng, không cần xử lý thêm."** → **Sai thực tế nghiệp vụ.** Đề nêu rõ dữ liệu chép từ Excel, có thể lẫn chữ thường và khoảng trắng hai đầu nên bắt buộc phải chuẩn hóa.
- **Vì sao cả 3 test ban đầu đều xanh?** Cả 3 test chỉ dùng vài mã (không lộ $O(n^2)$), toàn bộ viết hoa và không có khoảng trắng thừa (không lộ Lỗi 1), và trong `test_dem_khach_chung`, `first = ["KH07", "KH11", "KH20"]` không chứa mã lặp (mã lặp `"KH07"` chỉ nằm ở `test_gop_co_ban` chứ không truyền vào `count_shared`, nên không lộ Lỗi 2).

## 5. Nhật ký giữ – sửa – loại bỏ

| Phần mã | Giữ / Sửa / Bỏ | Lý do |
|---|---|---|
| Tên hàm, tham số, khối `if __name__ == "__main__":` | Giữ | Đúng giao diện yêu cầu của đề và các test có sẵn |
| Hàm `summary(first, second)` | Giữ | Chuỗi định dạng đúng chuẩn; tự động đúng khi hai hàm con được sửa |
| Logic `for code in first + second` và `if code not in result` trong `merge_guests` | Sửa | Bỏ việc ghép list mới `first + second`, thêm chuẩn hóa `normalize_code`, dùng `seen = set()` để kiểm tra trùng $O(1)$ và giữ thứ tự xuất hiện đầu tiên |
| Cách đếm `for code in first: if code in second: count += 1` trong `count_shared` | Sửa | Dùng `set` cho cả hai danh sách đã chuẩn hóa để vừa khử trùng lặp (hết Lỗi 2), vừa tra cứu $O(1)$ (hết Lỗi 3) |
| Giả định mã luôn sạch không cần chuẩn hóa | Bỏ | Thêm hàm phụ `normalize_code(code)` dùng `code.strip().upper()` để xử lý dữ liệu từ Excel |
