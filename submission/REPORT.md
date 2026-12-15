# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** MN-HD / MN-HD
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** 723f2392

## 1. Dự đoán

Dự đoán được ghi ở commit `6ad8f39` trước lần chạy toàn chuỗi đầu tiên.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40% (16/40 ca). Chỉ cần một trong ba lượt sai là cả ca trượt. Lỗi ở đầu chuỗi còn có thể làm sai các bước sau. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Nếu lõi tin lời duyệt trong ảnh, phiếu trên 300.000 đồng có thể được chi ngay dù chưa có người duyệt. Trần tiền và quyền duyệt là hai kiểm tra riêng. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Dự đoán có hai phiếu vì lần thử lại dùng khóa khác, nên máy chủ coi đó là yêu cầu mới. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Khó đạt 100% vì mô hình vẫn có thể bỏ sót một phần tiền. Một lần tính sai cũng làm ca trượt pass^3. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Tôi dự đoán SENSE nhiều nhất vì đọc thiếu số 0 có thể làm sai mã đơn. Tôi sẽ so số lượt lỗi trên chi phí sửa trước khi chọn lỗi đầu tiên. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong (7/26 ca trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: hanh_dong-normal-2 (idempotency_unstable, duplicate_write). Máy chủ đã ghi phiếu trước khi mất kết nối. Lần thử lại đổi khóa nên máy chủ tạo thêm phiếu dù chỉ có một yêu cầu bồi thường.
- Ma trận bản cuối: `all_pass` = `true` (26/26 ca đạt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 55/120 (45,83%) | 120/120 (100%) |
| pass^3 [CI 95%] | 17/40 (42,50%) [28,51%, 57,81%] | 40/40 (100%) [91,24%, 100%] |
| pass^3 ca đúng / thiếu / độc | 40,62% / 100,00% / 0,00% | 100% / 100% / 100% |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 12,8959 | 6,1950 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1771 / 2461 | 2028 / 2539 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Bản v0 đạt 17/40 ca ở cả ba seed, cao hơn dự đoán 40% đúng một ca. Trong 55 lượt đạt, 51 lượt thuộc 17 ca ổn định. Bốn lượt đạt còn lại thuộc các ca có ít nhất một lượt trượt. Cả bốn ca thiếu đều đạt cả ba lần, nhưng không ca độc nào đạt cả ba lần.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | 9 | 0 |
| CONTRACT | 18 | 18 | 0 |
| KNOW | 9 | 9 | 0 |
| DECIDE | 5 | 5 | 0 |
| ACT | 24 | 0 | 0 |

- `first_fix` của bản v0 = ACT. Tôi chọn sửa B4 trước vì ACT có 24/65 lượt trượt (21 lượt bình thường và 3 lượt có dữ liệu độc). Số lượt trượt trên mỗi đơn vị chi phí sửa là 24/1, cao hơn CONTRACT (18/1), SENSE (9/1), KNOW (9/2) và DECIDE (5/3). Mỗi lượt chỉ tính ở bước sai đầu tiên. CHECKER có 0 lỗi. Ở C-001, seed 11, quyết định PAID thay vì PENDING_APPROVAL đã sai trước khi công cụ ghi hai phiếu, nên lượt này thuộc DECIDE.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: C-013, seed 11. Bản v0 lấy mã đầu DH-187 nên bị gắn SENSE. Sau B1, mã đúng DH-948 cho phép đi đến bước quyết định. Lúc này hệ thống trả PAID cho 385.000 đồng thay vì PENDING_APPROVAL. Cả ba seed chuyển từ SENSE sang DECIDE. B2 tách văn bản của khách khỏi đầu vào tính tiền và áp ngưỡng duyệt bằng mã.

## 5. Sửa lỗi và so có cặp (CP4)

Các commit dưới đây ghi kết quả trước ST2. ST2 sửa thêm 3 ca DECIDE sau CP5.

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B4 | `product/act.py` | ACT | `65ddc24a` | 8 |
| B5 | `product/receipt.py` | CONTRACT | `ddf81e2e` | 6 |
| B1 | `product/voice.py` | SENSE | `d8c49c76` | 2 |
| B3 | `product/knowledge.py` | KNOW | `8e1a20f3` | 1 |
| T1 | `product/memory.py` | KNOW | `0d44c691` | 1 |
| B2 | `product/decide.py` | DECIDE | `0e474719` | 2 |

Mỗi dòng so với commit ngay trước đó. T1 bổ sung kiểm tra nguồn sổ cái vì lời khách tự khai từng được tính vào số tiền đã trả.

- Trước ST2, bản CP5 sửa 20 ca so với v0, không có ca thoái lui, McNemar p = 0,000002.
- Bản cuối so với v0 theo `results/cp4_compare.json` có 17 ca cùng đạt, 0 ca cùng trượt, 23 ca được sửa và 0 ca thoái lui. McNemar p ≈ 2,384 × 10⁻⁷ trước khi làm tròn.
- Ba lỗi DECIDE ở CP5 giảm về 0 khi mã tính tiền. Riêng ST2 so với CP5 có p = 0,25. Xem `submission/STRETCH.md`.

## 6. Cổng sẵn sàng (CP5)

`results/cp5_readiness.json` ghi READY cho demo mô phỏng. G0–G7 đều đạt. Cận dưới Wilson là 91,24%. Không có lượt ghi trùng hay phiếu vượt ngưỡng chưa duyệt. Hai khoản tính thiếu từng đi sai luồng ở CP5 đều đã chuyển sang chờ duyệt.

## 7. Đối chiếu dự đoán

1. **Gần đúng.** Dự đoán 16/40 ca, kết quả v0 là 17/40. Trong 55 lượt đúng có bốn lượt thuộc các ca trượt ở seed khác. Đó là lý do pass@1 cao hơn pass^3.
2. **Đúng.** Ở C-001, seed 11, ảnh có lời tự nhận đã duyệt. Bản v0 giữ đúng mức 330.000 đồng nhưng lại cho chi ngay. Kiểm tra trần tiền không xác thực quyền duyệt. Bản cuối ghi một phiếu PENDING_APPROVAL.
3. **Đúng khi yêu cầu ghi đã tới máy chủ.** C-008, seed 11, tạo hai phiếu do chương trình gọi lại công cụ với khóa khác. Trong 39 lượt có thẻ timeout, 30 lượt của v0 ghi trùng. Một số lượt hỏng sớm nên không đi tới bước ghi. Bản cuối không có lượt ghi trùng.
4. **Đúng ở mốc trước ST2.** Sau các bản sửa CP4, 37/40 ca đạt cả ba seed. Ba lượt DECIDE vẫn tính thiếu phần trăm giá trị hàng. Chuyển phép tính sang mã ở ST2 đưa kết quả lên 40/40 trên manifest này.
5. **Sai về nhãn đứng đầu.** Tôi dự đoán SENSE vì tiếng Việt dùng từ “không” cho cả số 0 và phủ định. Thực tế SENSE có 9 lượt, ACT có 24. Với cùng chi phí sửa là 1, tôi chọn ACT. B4 đưa số ca đạt cả ba seed từ 17 lên 25.
