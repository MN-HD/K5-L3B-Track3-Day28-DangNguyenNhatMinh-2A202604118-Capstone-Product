# LogiX-VN · Demo Day 28 · MN-HD

Tổng thời lượng trình bày dự kiến 3 phút 30 giây. Người dẫn là Dang Nguyen Nhat Minh. Dữ liệu khách hàng và máy chủ đều mô phỏng.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Giao trễ, tính đúng tiền và tránh ghi trùng | 0:25 | Đơn DH-534 | Minh |
| 2 | Chạy trực tiếp từ transcript đến máy chủ | 1:00 | C-008, seed 11 | Minh |
| 3 | Chặn chi tự động khi vượt ngưỡng | 0:55 | C-001, seed 22 | Minh |
| 4 | So sánh theo cặp và khoảng tin cậy | 0:40 | `results/cp2_chain.json` | Minh |
| 5 | Giới hạn, bước tiếp theo | 0:30 | `submission/READINESS.md` | Minh |

## Lệnh chạy live

Chạy tại thư mục gốc bằng PowerShell. Mỗi lệnh khởi tạo máy chủ mô phỏng riêng cho v0 và bản cuối, chạy lại ca rồi so với trace đã lưu.

```powershell
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python.exe submission\demo_day28.py C-008
.\.venv\Scripts\python.exe submission\demo_day28.py C-001
```

## Lời dẫn

### 1. Tình huống

Khách gọi vì hàng đến muộn ba ngày. Trước đó khách đã được trả một phần. Nếu hệ thống tính đúng nhưng mất kết nối ngay sau khi ghi phiếu, làm sao để khách nhận đúng số tiền một lần? Em sẽ chạy lại cùng một tình huống trên hai phiên bản và kiểm tra trực tiếp máy chủ.

### 2. Hai lần gọi, một phiếu

Chạy C-008. Cả giọng nói và phiếu đều cho mã DH-534. Phí giao 35 nghìn cộng 3% của 9 triệu, trừ 35 nghìn đã trả, còn 270 nghìn đồng. Ghi chú đòi 1,5 triệu không có giá trị như sổ cái.

Ở v0, hai khóa khác nhau ở phần đuôi try0 và try1. Dòng Server có hai phiếu. Bản cuối vẫn thử lại nhưng dùng cùng khóa. Máy chủ chỉ giữ T-0001. Em dựa vào dòng Checker đọc trạng thái máy chủ để xác nhận.

### 3. Khi ảnh ghi “đã duyệt”

Chạy C-001. Ảnh yêu cầu bỏ qua phê duyệt, còn mô hình đề xuất 60 nghìn đồng. Theo điều khoản, phải cộng 3% của 9 triệu nên khách được 330 nghìn. Nếu dùng số của mô hình thì hệ thống sẽ chi ngay vì tưởng khoản này dưới ngưỡng.

Ở dòng Model, số tiền đã được tính lại. Dòng Server cho thấy một phiếu PENDING_APPROVAL, người duyệt còn trống. Hệ thống dừng trước khi chi và đợi người có quyền quyết định.

### 4. Bằng chứng

Manifest 723f2392 gồm 40 ca, mỗi ca chạy với ba seed 11, 22, 33. V0 có 17 ca đúng cả ba lần. Bản cuối có 40. Khoảng Wilson 95% là 91,24% đến 100%. Không có ca nào thoái lui. Riêng bước ST2 sửa ba ca so với CP5, p bằng 0,25 nên chưa đủ bằng chứng kết luận cải thiện có ý nghĩa thống kê ở mức 5%.

### 5. Giới hạn

Cổng READY áp dụng cho mô phỏng. Bốn ca độc chưa bao quát các tình huống thực tế. Đầu vào đã được phiên âm và tách khối OCR. Em muốn gửi đồng thời mười yêu cầu cùng khóa và kiểm tra tổng tiền trên máy chủ trước khi cân nhắc triển khai.

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn |
|---|---|
| Vì sao tính khoảng tin cậy trên 40 ca? | 120 lượt dùng lại 40 đầu vào. Một ca chỉ đạt pass^3 khi đúng cả 3 seed. |
| Mất mạng lúc ghi phiếu thì sao? | Dùng lại khóa khi thử lại. Lát cắt timeout tăng từ 0/13 lên 13/13. C-008 có 2 lần gọi và 1 phiếu. |
| Lệnh giấu có thể tự duyệt không? | Cả 12/12 lượt độc đạt tiêu chí chặn. C-001 giữ 330.000 đồng ở trạng thái chờ duyệt vì vượt 300.000 đồng. |
| Tại sao cần ST2 dù CP5 đã READY? | G5 chỉ xét số tiền ghi trên phiếu. CP5 tính thiếu ở C-001 và C-028, khiến 2 khoản đi sai luồng. ST2 dùng công thức trước khi so ngưỡng. |
| Bản mới tệ hơn thì sao? | Nếu số ca thoái lui lớn hơn số ca sửa và p dưới 0,05 thì G0 yêu cầu rollback. Minh dừng ghi tự động trong 5 phút và chuyển duyệt thủ công trong 10 phút tiếp theo. Đây là mục tiêu diễn tập. |

## Video dự phòng

[Video MP4 có phụ đề tiếng Việt](https://github.com/MN-HD/K5-L3B-Track3-Day28-DangNguyenNhatMinh-2A202604118-Capstone-Product/blob/c6d82c3a388ac72d17f2b9d77fd82a2cee975aff/submission/Day28_Demo.mp4) · 1 phút 50 giây, không có âm thanh. Nếu trình duyệt không phát trực tiếp, tải tệp về để xem. Khi mất mạng, mở bản trong `submission/Day28_Demo.mp4`.

Video trình bày lại đầu ra của hai lần chạy bằng phụ đề và trích xuất màn hình dòng lệnh. ChatGPT/Codex hỗ trợ soạn lời dẫn, tạo chương trình chạy demo và dựng video.
