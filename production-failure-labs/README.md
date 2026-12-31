# Production Failure Labs

[English](README.en.md)

Chạy sáu sự cố, đối chiếu kết quả trước và sau khi sửa.

Mở terminal tại thư mục này. Chọn Python 3.10+ hoặc Docker Compose. Không cần dịch vụ ngoài. Các con số là kết quả của mô hình kiểm thử trên máy, không phải benchmark.

```sh
python -X utf8 labs.py all --lang vi
# hoặc
docker compose run --rm labs all --lang vi
```

Mỗi dòng hiển thị giá trị trước và sau. Chương trình dừng với lỗi nếu khác kỳ vọng. Thay all bằng tên một lab để chạy riêng.

## pool · Pool cạn sau lỗi SQL

`python -X utf8 labs.py pool --lang vi`

Một truy vấn lỗi bỏ quên kết nối duy nhất. Theo dõi số kết nối rảnh từ 0 lên 1 khi trả trong finally. Việc trả kết nối trong hệ thật còn cần rollback giao dịch lỗi.

[Thử tình huống liên quan](https://techcraft-official.github.io/awesome-engineering/repo/developer-roadmap/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

## stampede · Cùng đọc một khóa

`python -X utf8 labs.py stampede --lang vi`

Chặn tám luồng tại cache miss. Kiểm tra lại khóa trong vùng đồng bộ giúp giảm số lượt đọc nguồn giả lập từ 8 xuống 1. Thử thay một tiến trình bằng hai, khóa cục bộ còn đủ không?

[Thử tình huống liên quan](https://techcraft-official.github.io/awesome-engineering/repo/awesome-redis/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

## payment · Mất phản hồi sau commit

`python -X utf8 labs.py payment --lang vi`

Gửi cùng mã đơn hai lần. Sổ cái SQLite giảm từ 200 xuống đúng 100 khi ghi khóa duy nhất và bút toán cùng giao dịch. Thử lại với số tiền khác phải bị từ chối. Cổng thanh toán ngoài cần cơ chế đối soát riêng.

[Thử tình huống liên quan](https://techcraft-official.github.io/awesome-engineering/repo/system-design-101/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)
[Học tiếp trên Udemy · Payment System](https://dub.sh/payment-udemy)

## deadlock · Hai luồng chờ nhau

`python -X utf8 labs.py deadlock --lang vi`

Hai luồng giữ hai khóa theo thứ tự ngược. Thử lấy khóa thứ hai mà không chặn để quan sát hai cạnh chờ. Thống nhất thứ tự để cả hai hoàn thành, còn 0 cạnh tạo vòng.

[Thử tình huống liên quan](https://techcraft-official.github.io/awesome-engineering/repo/eng-practices/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

## retry · Ba tầng cùng thử lại

`python -X utf8 labs.py retry --lang vi`

Mỗi tầng gọi tối đa ba lần trong mô hình luôn timeout. Chuyển quyền retry lên một tầng làm số lần chạm nguồn giảm từ 27 xuống 3. Kiểm tra thêm deadline trước khi áp dụng.

[Thử tình huống liên quan](https://techcraft-official.github.io/awesome-engineering/repo/public-apis/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

## replica · Đọc lại thấy tên cũ

`python -X utf8 labs.py replica --lang vi`

Bản sao SQLite dừng ở phiên bản 1 sau khi primary ghi phiên bản 2. So sánh mốc tối thiểu của phiên và đọc primary khi cần. Sao lưu lần nữa để kiểm tra replica bắt kịp.

[Thử tình huống liên quan](https://techcraft-official.github.io/awesome-engineering/repo/talent-plan/vi/?utm_source=github&utm_medium=referral&utm_campaign=production-failure-labs)

---

[Góp ý bằng một ví dụ có thể tái hiện](https://github.com/techcraft-official/production-incident-handbook/issues/new) · [Lưu repo bằng Star](https://github.com/techcraft-official/production-incident-handbook)
