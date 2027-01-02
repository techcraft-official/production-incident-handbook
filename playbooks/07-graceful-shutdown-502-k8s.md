# Playbook 07 — Graceful Shutdown & Lỗi `502/504` khi Deploy Kubernetes

## 1. Triệu chứng
- Cứ mỗi lần rolling deploy hoặc scale down pod, một nhóm nhỏ người dùng gặp `502 Bad Gateway`, `504 Gateway Timeout` hoặc `connection reset by peer`.
- Kiểm tra Database vẫn thấy đơn hàng đã được ghi xong; chạy lại test tích hợp không tái hiện lỗi.

## 2. Ba metric kiểm tra đầu tiên
1. **Biểu đồ `502/503/504` theo mốc thời gian deploy** (có trùng khít thời điểm pod chuyển sang `Terminating` không?).
2. **Event timeline của pod:** thời điểm nhận `SIGTERM` vs thời điểm kube-proxy / Ingress / ALB rút IP khỏi danh sách target.
3. **Log đóng kết nối của ứng dụng:** app có đóng HTTP server hoặc DB pool ngay khi còn request *in-flight* chưa trả phản hồi?

## 3. Nguyên nhân gốc thường gặp
- **Race condition khi tắt pod:** Kubernetes gửi `SIGTERM` **song song** với việc cập nhật Endpoints / Ingress. Nếu app đóng port ngay ở `t = 0ms`, traffic mới vẫn được đẩy tới pod trong `2–5s` tiếp theo và ăn `502`.
- **Không xử lý `SIGTERM` (hoặc chạy dưới shell wrapper nuốt tín hiệu):** process bị `SIGKILL` cứng sau `terminationGracePeriodSeconds`, cắt ngang request đang ghi DB xong nhưng chưa kịp gửi HTTP response.
- **Đóng DB Pool / Redis trước khi drain HTTP request:** request đang chạy dở bị lỗi `pool closed` ở chặng cuối.
- **Keep-Alive mismatch:** LB/Ingress giữ connection dài hơn `keepAliveTimeout` của server (Node.js mặc định `5s`), server đóng socket đúng lúc LB vừa đẩy request mới vào.

## 4. Giảm thiểu tức thì (Mitigation)
- Giảm tốc độ rollout (`maxUnavailable: 0`, `maxSurge: 1`) để tránh nhiều pod cùng rời pool một lúc.
- Tránh deploy trong đúng đỉnh traffic nếu service chưa có `preStop` và graceful drain chuẩn.

## 5. Khắc phục triệt để & Phòng ngừa
- **Áp dụng đúng 4 bước Graceful Shutdown:**
  1. Gắn `lifecycle.preStop` (`sleep 5–10s`) để Ingress/LB kịp rút endpoint trước khi app ngừng listen.
  2. Khi nhận `SIGTERM`: đánh dấu readiness fail, dừng nhận kết nối mới (`server.close()`), nhưng **giữ nguyên DB/Redis** cho các request *in-flight* hoàn tất.
  3. Đặt timeout nội bộ cho bước drain (ví dụ `20s`), sau đó mới đóng DB Pool, Redis và dừng Kafka consumer an toàn.
  4. Đặt `terminationGracePeriodSeconds` > `preStop + max_request_duration + margin` (ví dụ `45–60s`).
- **Đồng bộ Keep-Alive:** đặt `server.keepAliveTimeout` **lớn hơn** idle timeout của ALB/Ingress (ví dụ LB `60s` → app `65s`, `headersTimeout = 66s`).
- **Thiết kế API ghi an toàn với Idempotency Key** phòng khi mạng đứt đúng lúc response quay về.

---

> **Thử trên TechCraft Hub** · [Bớt một máy khi đang có tải](https://techcraft-official.github.io/playgrounds/load-balancer/vi/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_07) · **EN** [Remove a server under load](https://techcraft-official.github.io/playgrounds/load-balancer/en/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_07)
>
> **Đi sâu hơn từ chủ đề này (TechCraft):** Khung trên giúp cắt nhanh lỗi `502` khi rolling deploy; phần chuyên sâu phân tích keep-alive race giữa Ingress và Pod, in-flight request draining và kiểm chứng trước khi rollout.
> - **Đọc chuyên sâu:** [Backend Internals (Dev Insider)](https://www.patreon.com/collection/2114789)
> - **Xem giáo trình và học phí:** [Backend Engineering chuẩn Production (Udemy)](https://dub.sh/backend-udemy)
> - **Tài liệu liên quan trên GitHub:** [`engineering-cheatsheets/kubernetes-graceful-shutdown.md`](https://github.com/techcraft-official/engineering-cheatsheets/blob/main/cheatsheets/kubernetes-graceful-shutdown.md)
