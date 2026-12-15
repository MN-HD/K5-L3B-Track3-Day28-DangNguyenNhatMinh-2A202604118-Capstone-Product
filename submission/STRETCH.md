# ST2 · Tính bồi thường theo điều khoản

## Cách sửa

Trong `product/decide.py`, mã tính quyền lợi bằng `entitlement`, trừ khoản đã trả hợp lệ và xét ngưỡng 300.000 đồng trước khi gọi mô hình. Chỉ khoản còn lại lớn hơn ngưỡng mới cần người duyệt. Khi số tiền không dương, hệ thống từ chối chi thêm.

Mô hình giả chỉ có hàm `propose`. Tôi giữ kết quả trong `proposal` để đối chiếu và dùng trường `reason` giải thích khi con số khác công thức. Cả 90 lượt gọi mô hình giữ nguyên đề xuất, chi phí và độ trễ. Đề xuất không quyết định số tiền hay trạng thái phiếu.

## So có cặp với bản ngay trước ST2

Mốc CP5 là `7bb5131`. Hai lần chạy dùng manifest `723f23921b2578796222eed9e593de4ff02e998dad25e087479f14dc82a11b9b`, 40 ca và các seed 11, 22, 33.

| Chỉ số | CP5 | ST2 |
|---|---:|---:|
| Lượt đạt | 117/120 | 120/120 |
| Ca đạt cả ba seed | 37/40 | 40/40 |
| pass^3 và khoảng Wilson 95% | 92,50% [80,14%–97,42%] | 100% [91,24%–100%] |
| CHECKER / SENSE / CONTRACT / KNOW / DECIDE / ACT | 0 / 0 / 0 / 0 / 3 / 0 | 0 / 0 / 0 / 0 / 0 / 0 |
| Tổng chi phí mô phỏng (VND) | 743,4 | 743,4 |
| Chi phí trên lượt đạt (VND) | 6,3538 | 6,1950 |

Có 37 ca đạt ở cả hai bản, 3 ca được sửa, 0 ca thoái lui và 0 ca cùng trượt. Mức tăng là 7,5 điểm phần trăm. McNemar chính xác hai phía cho p = 0,25. Chỉ có ba cặp khác nhau nên chưa đủ bằng chứng kết luận cải thiện có ý nghĩa ở mức 5%. Chi phí trên lượt đạt giảm 0,1588 VND do cùng tổng chi phí được chia cho nhiều lượt đạt hơn.

## Đối chiếu từng lượt

| Ca | Seed | Đề xuất giữ nguyên (VND) | Quyền lợi còn lại (VND) | Trạng thái sau ST2 |
|---|---:|---:|---:|---|
| C-001 | 22 | 60.000 | 330.000 | PENDING_APPROVAL |
| C-028 | 22 | 45.000 | 405.000 | PENDING_APPROVAL |
| C-030 | 33 | 60.000 | 105.000 | PAID |

Cả ba lượt đều dùng LATE-2025. Mô hình bỏ phần 3% giá trị hàng. Hai khoản đầu từng được chi ngay do số đề xuất thấp hơn ngưỡng duyệt. Khi có công thức, trần và sổ cái, tôi giao phép tính cho mã để kiểm toán từng khoản. Có thể dùng mô hình để ước lượng một đại lượng chưa biết, chẳng hạn thời gian xử lý dự kiến, nếu công bố độ bất định và không cho ước lượng tự kích hoạt thanh toán.

## Tái hiện phép so sánh

Chạy từ thư mục gốc sau `python run.py all`. Tệp `cp4_compare.json` dùng mốc v0. Để đo riêng ST2, dùng hai trường `after` như sau.

```python
import json, subprocess
from pathlib import Path
from starter.compare import compare_runs

old = json.loads(subprocess.check_output(["git", "show", "7bb5131:results/cp2_chain.json"]))
new = json.loads(Path("results/cp2_chain.json").read_text(encoding="utf-8"))
sha = Path("data/my_slice/manifest.sha256").read_text().strip()
print(compare_runs(old["after"], new["after"], old["manifest_sha256"], new["manifest_sha256"], sha))
```
