# Playbook 03 — Database Migration gây Lock Queue & treo API

## Vì sao lệnh thêm cột còn đang chờ đã làm trang đơn hàng bị treo?

Ba phiên PostgreSQL cùng truy cập bảng `orders` theo thứ tự sau.

| Phiên | Thao tác | Trạng thái |
|---|---|---|
| A | Đọc xong nhưng transaction vẫn mở | Giữ khóa đọc |
| B | `ALTER TABLE orders ADD COLUMN note text` | Chờ A nhả khóa |
| C | Đọc một đơn theo ID | Chờ sau B |

B đang đợi khóa `ACCESS EXCLUSIVE`. Yêu cầu của C xung đột với yêu cầu của B đã xếp hàng trước. Nếu B rút khỏi hàng đợi và chỉ có ba phiên này, C có thể đọc cùng A.

Dùng [pg_blocking_pids](https://www.postgresql.org/docs/current/functions-info.html#FUNCTIONS-INFO-SESSION) để lần theo từng bước từ C đến B rồi từ B đến A. Kiểm tra phiên, ứng dụng và giao dịch liên quan trước khi quyết định can thiệp.

[Chế độ khóa / PostgreSQL lock modes](https://www.postgresql.org/docs/current/explicit-locking.html)

## 1. Triệu chứng
- Ngay sau khi chạy migration (`ALTER TABLE`, `CREATE INDEX`), hàng loạt câu `SELECT`/`INSERT`/`UPDATE` bình thường bỗng đứng hình hàng chục giây.
- CPU DB có thể không cao, nhưng số kết nối đang chờ (`waiting` / `Lock`) tăng vọt chạm trần pool.

## 2. Ba metric kiểm tra đầu tiên
1. Xem `pg_stat_activity` để tìm phiên có `wait_event_type = 'Lock'`. Đối chiếu `pid` với `pg_locks` để xem loại khóa (`mode`) và khóa đã được cấp hay đang chờ (`granted`).
2. Gọi `pg_blocking_pids(pid)` cho phiên bị chặn. Lặp lại với từng PID trả về để tìm đầu chuỗi. Một phiên có thể bị chặn bởi nhiều phiên khác.
3. **Replication Lag** trên Read Replica (nếu chạy backfill khối lượng lớn).

## 3. Nguyên nhân gốc thường gặp
- Chạy `CREATE INDEX` không kèm `CONCURRENTLY` trên bảng lớn (chặn ghi suốt lúc dựng index).
- `ALTER TABLE` xin `AccessExclusiveLock` bị 1 transaction đọc lâu chặn lại → tạo **Lock Queue** chặn mọi truy vấn `SELECT` mới đến sau.
- Chạy `UPDATE` hàng triệu dòng trong 1 transaction duy nhất làm phình WAL, bloat và lag Replica.
- Thêm cột `NOT NULL` không tương thích ngược khi pod cũ và pod mới chạy song song trong Rolling Deploy.

## 4. Giảm thiểu tức thì (Mitigation)
- Nếu DDL đang chờ và chủ phiên xác nhận có thể dừng, cân nhắc hủy câu lệnh. Kiểm tra trạng thái transaction và chuỗi chờ sau đó.
- Nếu `CREATE INDEX CONCURRENTLY` bị hủy, kiểm tra trạng thái index và lập phương án xử lý index `INVALID` trước khi chạy lại.
- Nếu lỗi do pod cũ thiếu cột mới, rollback deployment hoặc sửa nhanh khả năng tương thích ngược (cho phép `NULL` tạm thời).

## 5. Khắc phục triệt để & Phòng ngừa
- Đặt `lock_timeout` cho phiên migration theo thời gian chờ mà ứng dụng chịu được. Giới hạn này áp dụng cho mỗi lần chờ lấy khóa.
- Tuân thủ quy trình **Expand → Backfill → Validate** (`CHECK ... NOT VALID` → `VALIDATE CONSTRAINT`).
- Tạo index trên bảng nóng bằng `CREATE INDEX CONCURRENTLY` (ngoài block transaction).
- Chia backfill thành các lô theo khóa chính. Điều chỉnh số dòng và thời gian nghỉ theo tải ghi và độ trễ replica.

---

<details>
<summary>Thử trên máy · Theo dõi hàng chờ A, B, C / Run locally · Trace the A, B, C wait queue</summary>

Python 3.13.3 · 2027-01-02 · Dữ liệu giả lập / Synthetic data

```python
# Simplified model: one table, two lock modes, three sessions
def blockers(queue):
    return {pid: [p for p, mode in queue[:i]
                  if mode == "exclusive" or want == "exclusive"]
            for i, (pid, want) in enumerate(queue)}
q = [("A", "read"), ("B", "exclusive"), ("C", "read")]
before = blockers(q)
after = blockers([q[0], q[2]])
assert before["C"] == ["B"] and before["B"] == ["A"]
assert after["C"] == []
print(before, after)
```

Kết quả / Output

```text
{'A': [], 'B': ['A'], 'C': ['B']} {'A': [], 'C': []}
```

C chờ B, B chờ A. Nếu B rời hàng đợi, C đọc được dù A vẫn mở. Chỉ xét ACCESS SHARE và ACCESS EXCLUSIVE trên một bảng. Đây là mô hình Python, chưa chạy PostgreSQL thật. Phiên khác có thể thay đổi kết quả.

C waits for B, B waits for A. C can read once B leaves. This Python model covers only ACCESS SHARE and ACCESS EXCLUSIVE on one table. It has not been run on PostgreSQL. Other sessions can change the outcome.

</details>

> **Thử trên TechCraft Hub** · [Tìm phiên đang chặn lệnh đọc](https://techcraft-official.github.io/playgrounds/migration/vi/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_03) · **EN** [Trace a blocked read](https://techcraft-official.github.io/playgrounds/migration/en/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_03)
>
> **Đi sâu hơn từ chủ đề này (TechCraft):** Playbook này tóm tắt hướng tháo gỡ khi migration gây chờ lock; bản đầy đủ hướng dẫn thiết kế schema an toàn ngay từ đầu, kiểm soát lock_timeout và chiến lược backfill production.
> - **Đọc chuyên sâu:** [Production Database Design (Dev Insider · trọn bộ P1–P35)](https://www.patreon.com/collection/2489303)
> - **Xem giáo trình và học phí:** [Production Database Design (Udemy)](https://dub.sh/db-design-udemy)
