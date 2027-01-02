# Production Incident Handbook (Tiếng Việt)

> Cẩm nang thực chiến chẩn đoán nhanh các sự cố Backend & Database phổ biến trên Production — đi theo luồng **Triệu chứng → 3 Metric đầu tiên → Nguyên nhân gốc → Giảm thiểu tức thì → Sửa triệt để → Phòng ngừa**.

**Ví dụ thực tế** · API timeout dù CPU database chỉ 20%? Giả sử một request mất 950 ms chờ kết nối và 20 ms chạy SQL. Tách thời gian chờ pool khỏi thời gian truy vấn rồi kiểm tra các giao dịch đang giữ kết nối.

[Phân tích sự cố](https://techcraft-official.github.io/cases/connection-pool/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-cases&utm_content=production-incident-handbook) · [Explore the case](https://techcraft-official.github.io/cases/connection-pool/en/?utm_source=github&utm_medium=referral&utm_campaign=production-cases&utm_content=production-incident-handbook)

**Example** · API timeout at 20% database CPU? Suppose a request spends 950 ms waiting for a connection and 20 ms on SQL. Separate acquisition from query time and inspect the transactions holding connections.

[Thử mô phỏng](https://techcraft-official.github.io/playgrounds/connection-pool/vi/?utm_source=github&utm_medium=referral&utm_campaign=engineering-lessons&utm_content=production-incident-handbook) · [Try the simulation](https://techcraft-official.github.io/playgrounds/connection-pool/en/?utm_source=github&utm_medium=referral&utm_campaign=engineering-lessons&utm_content=production-incident-handbook)

Thiết kế bởi **TechCraft** theo tinh thần `Production > Theory` và **Blameless Post-mortem** (gia cố hệ thống thay vì đổ lỗi cá nhân).

---

> **API timeout dù CPU database chỉ ở mức 20–40%. Nên xem metric nào trước?**
> [Đọc ví dụ miễn phí](./playbooks/01-api-timeout-low-db-cpu.md)
>
> [Bài tập trên TechCraft Hub · Lần theo trace của một checkout chậm](https://techcraft-official.github.io/awesome-engineering/repo/opentelemetry-demo/vi/?utm_source=github&utm_medium=referral&utm_campaign=engineering-lessons)
>
> [English · Trace a slow checkout](https://techcraft-official.github.io/awesome-engineering/repo/opentelemetry-demo/en/?utm_source=github&utm_medium=referral&utm_campaign=engineering-lessons)

**[Production Failure Labs](production-failure-labs/README.md)** · [English](production-failure-labs/README.en.md)
Chạy sáu sự cố, đối chiếu kết quả trước và sau khi sửa.

## Quy trình chẩn đoán sự cố 6 bước

```mermaid
flowchart LR
  A["1. Triệu chứng"] --> B["2. 3 Metric đầu tiên"]
  B --> C["3. Cô lập nguyên nhân"]
  C --> D["4. Giảm thiểu tức thì"]
  D --> E["5. Sửa triệt để"]
  E --> F["6. Blameless Post-mortem"]
```

## Danh mục Playbook

| # | Sự cố Production | Triệu chứng nhận diện nhanh | Playbook |
|---:|---|---|---|
| 01 | API timeout nhưng DB CPU chỉ `20–40%` | Slow query log trống, SQL lẻ `12ms`, nhưng `p99` > `2s` | [01-api-timeout-low-db-cpu.md](./playbooks/01-api-timeout-low-db-cpu.md) |
| 02 | Cache Stampede & Redis Failover | CPU DB dựng đứng ngay khi hot key hết hạn hoặc Redis rớt `30s` | [02-cache-stampede-redis-failover.md](./playbooks/02-cache-stampede-redis-failover.md) |
| 03 | DB Migration & Lock Queue | Chạy `ALTER TABLE` hoặc `CREATE INDEX` làm treo toàn bộ API | [03-zero-downtime-migration-lock.md](./playbooks/03-zero-downtime-migration-lock.md) |
| 04 | Connection Pool Exhaustion | Báo `pool exhausted`, tăng pool lên `200` càng chậm hơn | [04-connection-pool-exhaustion.md](./playbooks/04-connection-pool-exhaustion.md) |
| 05 | Retry Storm & Poison Pill DLQ | Traffic tự nhân `4×` khi DB chớm chậm, hoặc 1 tin lỗi treo cả Kafka partition | [05-retry-storm-poison-pill-dlq.md](./playbooks/05-retry-storm-poison-pill-dlq.md) |
| 06 | Deadlock `40P01` & Hot Row Contention | Flash sale / ví tiền nổ lỗi `deadlock detected` hoặc timeout chờ lock 1 dòng nóng | [06-deadlock-hot-row-contention.md](./playbooks/06-deadlock-hot-row-contention.md) |
| 07 | Graceful Shutdown & Lỗi `502` trên K8s | Cứ deploy giờ cao điểm là vài khách báo lỗi `502/504` dù đơn vẫn ghi xong vào DB | [07-graceful-shutdown-502-k8s.md](./playbooks/07-graceful-shutdown-502-k8s.md) |
| 08 | Read Replica Lag & Stale Read (`201 → 404`) | Tạo đơn `201 Created` nhưng `80ms` sau khách F5 thấy `404` hoặc mất dữ liệu vừa sửa | [08-read-replica-lag-stale-read.md](./playbooks/08-read-replica-lag-stale-read.md) |

## Biểu mẫu tổng kết sự cố

- [Mẫu Blameless Post-mortem 1 trang](./templates/blameless-postmortem-1page.md) · [Incident postmortem (EN)](./templates/blameless-postmortem-1page.en.md)

---

## Quy tắc vàng khi đang trực sự cố (On-Call)

1. **Giảm thiểu tác động trước, tìm lời giải đẹp sau:** ưu tiên khôi phục SLO (rollback, feature flag, rate limit, drain traffic lỗi) trước khi đào sâu root cause.
2. **Đừng thay đổi 3 cấu hình cùng lúc:** mỗi lần chỉnh phải ghi lại mốc thời gian để biết hành động nào thực sự có tác dụng.
3. **Bảo vệ bằng chứng:** lưu snapshot metrics, slow queries, `pg_stat_activity` hoặc thread dump trước khi bấm restart pod.
4. **Không dán token, password, PII** vào biên bản sự cố hay kênh chat công khai.

---

## Tự kiểm chứng · Reproduce the result

Retry · Khi giới hạn lượt thử lại, số lần gọi nguồn giảm từ 27 xuống 3.

Retry · Origin attempts, 27 → 3.

[Chạy 6 lab bằng Python](https://github.com/techcraft-official/production-incident-handbook/tree/main/production-failure-labs) · [Run the six labs](https://github.com/techcraft-official/production-incident-handbook/blob/main/production-failure-labs/README.en.md)

Trong thư mục `production-failure-labs` · From the lab directory

```sh
python -X utf8 labs.py retry --lang vi
python -X utf8 labs.py retry --lang en
```

Kết quả mô phỏng · Simulated results, not production benchmarks.

| Lab | Chỉ số · Metric | Trước → Sau · Before → After |
|---|---|---|
| pool | Kết nối rảnh · Free connections | 0 → 1 |
| stampede | Lượt đọc nguồn · Origin reads | 8 → 1 |
| payment | Đơn vị bị trừ · Debited units | 200 → 100 |
| deadlock | Cạnh chờ vòng · Circular wait edges | 2 → 0 |
| retry | Lượt gọi nguồn · Origin calls | 27 → 3 |
| replica | Phiên bản đọc · Observed version | 1 → 2 |

## Học tiếp · Further study

Phân biệt thời gian chờ trong ứng dụng với thời gian xử lý ở database. *Separate time spent waiting in the app from execution time in the database.*

- [Dev Insider · Backend Internals (VI)](https://www.patreon.com/collection/2114789)
- [Udemy · Backend Engineering (VI)](https://dub.sh/backend-udemy)

<details>
<summary>Khám phá tài liệu khác · More resources</summary>

- [Dev Insider · Đọc miễn phí bài đầu](https://www.patreon.com/posts/155821288?collection=2114789)
- [Dev Insider · Database Internals](https://www.patreon.com/collection/2115129)
- [Dev Insider · Database Optimization](https://www.patreon.com/collection/2555584)
- [Udemy · Database Internals](https://dub.sh/database-udemy)
- [Udemy · Production Database Design](https://dub.sh/db-design-udemy)
- [Udemy · Payment System · Thiết kế hệ thống thanh toán](https://dub.sh/payment-udemy)

</details>

- **Tài liệu liên quan trên GitHub:** [`backend-engineering-roadmap`](https://github.com/techcraft-official/backend-engineering-roadmap) · [`database-internals`](https://github.com/techcraft-official/database-internals) · [`system-design-visualized`](https://github.com/techcraft-official/system-design-visualized) · [`distributed-systems-patterns`](https://github.com/techcraft-official/distributed-systems-patterns) · [`engineering-cheatsheets`](https://github.com/techcraft-official/engineering-cheatsheets)

Giấy phép: [MIT](./LICENSE)
