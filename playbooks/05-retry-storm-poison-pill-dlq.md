# Playbook 05 — Retry Storm & Poison Pill Message trên Hàng Đợi

## 1. Triệu chứng
- **Retry Storm:** dịch vụ vừa chớm quá tải `3s`, đáng lẽ tự hồi nhưng lại chết kéo dài hàng chục phút với traffic nội bộ cao gấp `3–5×` bình thường.
- **Poison Pill:** consumer lag trên Kafka/RabbitMQ dựng đứng hàng chục nghìn tin nhắn dù worker chạy `100%` công suất.

## 2. Ba metric kiểm tra đầu tiên
1. **Tỷ lệ Retry / Tổng Request** từ API Gateway và các client nội bộ.
2. **Consumer Offset Progress & Partition Lag** (có đúng 1 partition đứng im trong khi các partition khác vẫn chạy?).
3. **Top Error Signature** lặp đi lặp lại trong log consumer / DLQ rate.

## 3. Nguyên nhân gốc thường gặp
- Mọi service đều cấu hình retry cố định `3` lần liên tiếp **không có jitter** và **không có retry budget** (retry lồng nhau `3 × 3 = 9×` tải).
- **Poison Pill Message:** 1 bản tin lỗi schema/thiếu trường khiến consumer văng exception, không commit offset (hoặc NACK đẩy về đầu queue) và đọc lặp vô hạn.

## 4. Giảm thiểu tức thì (Mitigation)
- **Retry Storm:** tạm tắt hoặc giảm số lần retry ở tầng client/gateway nóng, shed load ưu tiên endpoint cốt lõi.
- **Poison Pill:** cách ly đúng bản tin lỗi (đẩy sang DLQ hoặc ghi nhận offset kèm snapshot payload an toàn để phân tích sau), mở đường cho các tin hợp lệ phía sau tiếp tục chạy.

## 5. Khắc phục triệt để & Phòng ngừa
- Dùng **Exponential Backoff + Full Jitter**, đặt **Retry Budget** (ví dụ tối đa `10%` lưu lượng) và chỉ retry lỗi tạm thời (`503`/timeout) trên thao tác **Idempotent**.
- Phân loại rạch ròi **Transient Error** (retry có trần) và **Permanent Error** (chuyển thẳng **DLQ**).
- Mỗi tin vào DLQ phải lưu kèm mã lỗi, stack trace, phiên bản consumer, gắn cảnh báo trực và có script **Replay Idempotent** sau khi vá bug.

---

> **Thử trên TechCraft Hub** · [Chia ngân sách timeout](https://techcraft-official.github.io/playgrounds/retry/vi/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_05) · **EN** [Budget a retry](https://techcraft-official.github.io/playgrounds/retry/en/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_05)
>
> **Đi sâu hơn từ chủ đề này (TechCraft):** Các bước này hỗ trợ chặn khuếch đại lỗi lúc on-call; nội dung đầy đủ đi sâu retry ownership, cô lập poison pill, drain backlog DLQ an toàn và khôi phục hệ thống ổn định.
> - **Đọc chuyên sâu:** [Backend Internals (Dev Insider)](https://www.patreon.com/collection/2114789)
> - **Xem giáo trình và học phí:** [Payment System (Udemy)](https://dub.sh/payment-udemy) · [Backend Engineering chuẩn Production (Udemy)](https://dub.sh/backend-udemy)
