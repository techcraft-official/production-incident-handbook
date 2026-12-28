# Production Incident Handbook (Tiếng Việt)

> Cẩm nang thực chiến chẩn đoán nhanh các sự cố Backend & Database phổ biến trên Production — đi theo luồng **Triệu chứng → 3 Metric đầu tiên → Nguyên nhân gốc → Giảm thiểu tức thì → Sửa triệt để → Phòng ngừa**.

Thiết kế bởi **TechCraft** theo tinh thần `Production > Theory` và **Blameless Post-mortem** (gia cố hệ thống thay vì đổ lỗi cá nhân).

---

## Danh mục Playbook

| # | Sự cố Production | Triệu chứng nhận diện nhanh | Playbook |
|---:|---|---|---|
| 01 | API timeout nhưng DB CPU chỉ `20–40%` | Slow query log trống, SQL lẻ `12ms`, nhưng `p99` > `2s` | [01-api-timeout-low-db-cpu.md](./playbooks/01-api-timeout-low-db-cpu.md) |
| 02 | Cache Stampede & Redis Failover | CPU DB dựng đứng ngay khi hot key hết hạn hoặc Redis rớt `30s` | [02-cache-stampede-redis-failover.md](./playbooks/02-cache-stampede-redis-failover.md) |
| 03 | DB Migration & Lock Queue | Chạy `ALTER TABLE` hoặc `CREATE INDEX` làm treo toàn bộ API | [03-zero-downtime-migration-lock.md](./playbooks/03-zero-downtime-migration-lock.md) |
| 04 | Connection Pool Exhaustion | Báo `pool exhausted`, tăng pool lên `200` càng chậm hơn | [04-connection-pool-exhaustion.md](./playbooks/04-connection-pool-exhaustion.md) |
| 05 | Retry Storm & Poison Pill DLQ | Traffic tự nhân `4×` khi DB chớm chậm, hoặc 1 tin lỗi treo cả Kafka partition | [05-retry-storm-poison-pill-dlq.md](./playbooks/05-retry-storm-poison-pill-dlq.md) |

## Biểu mẫu tổng kết sự cố

- [Mẫu Blameless Post-mortem 1 trang](./templates/blameless-postmortem-1page.md)

---

## Quy tắc vàng khi đang trực sự cố (On-Call)

1. **Giảm thiểu tác động trước, tìm lời giải đẹp sau:** ưu tiên khôi phục SLO (rollback, feature flag, rate limit, drain traffic lỗi) trước khi đào sâu root cause.
2. **Đừng thay đổi 3 cấu hình cùng lúc:** mỗi lần chỉnh phải ghi lại mốc thời gian để biết hành động nào thực sự có tác dụng.
3. **Bảo vệ bằng chứng:** lưu snapshot metrics, slow queries, `pg_stat_activity` hoặc thread dump trước khi bấm restart pod.
4. **Không dán token, password, PII** vào biên bản sự cố hay kênh chat công khai.

---

## Đọc thêm từ TechCraft

- Lộ trình nền tảng: [`backend-engineering-roadmap`](../backend-engineering-roadmap/README.md)
- Bài phân tích chuyên sâu (**5 phần mở miễn phí** trên Dev Insider): [Backend Internals](https://www.patreon.com/collection/2114789?view=expanded&source=github) · [Database Internals](https://www.patreon.com/collection/2115129?view=expanded&source=github)
- Khóa thực chiến (Udemy): [Backend Engineering](https://www.udemy.com/course/backend-engineering-hieu-sau-server-api-chuan-production/?couponCode=TECHCRAFT_BE_DEC13) · [Database Internals](https://dub.sh/database-udemy) · [Production Database Design](https://dub.sh/db-design-udemy)

Giấy phép: [MIT](./LICENSE)
