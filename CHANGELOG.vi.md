# Nhật ký thay đổi

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Các thay đổi trong bản dựng Windows không chính thức. Thay đổi riêng của upstream có trong [nhật ký thay đổi FreeHand](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Các phiên bản có dạng `<upstream>-win.<n>` (xem README).

## [0.2.2-win.4] - 2027-01-01

- Bổ sung tiếng Ả Rập và Hindi, nâng số ngôn ngữ hỗ trợ cho giao diện máy tính, hướng dẫn, lịch sử phát hành, khả năng tiếp cận và hình minh họa chào mừng lên 20.
- Thiết kế lại Dùng thử Delivery Guard với thẻ ví dụ rõ ràng, khoảng cách tốt hơn, tiêu điểm bàn phím và kiểu dáng theo chủ đề. Các lệnh hệ thống không dùng được khi hộp thoại modal mở sẽ bị vô hiệu hóa và khôi phục khi đóng.
- Cửa sổ Giới thiệu xác định Freehand DG là phiên bản Windows độc lập do ADADP AI LTD duy trì, giữ nguyên ghi nhận Microsoft và tuyên bố không liên kết.

## [0.2.2-win.3] - 2026-12-31

- Biên nhận Delivery Guard rõ ràng hơn, phân biệt kết quả, nguồn gốc chính xác của quyết định cục bộ và khả năng phê duyệt hiện tại. Chi tiết kỹ thuật vẫn khả dụng; các lần đọc trạng thái thụ động vẫn được kiểm toán mà không làm tràn cuộc trò chuyện.
- Giữ nguyên lượt rà soát đã chọn và dữ liệu biểu mẫu sau lỗi. Bằng chứng được làm mới khi cửa sổ lấy lại tiêu điểm và khi phát hiện thay đổi, hiển thị thời điểm kiểm tra cuối và vô hiệu hóa phê duyệt khi chưa rõ độ mới. Các biện pháp từ chối gắn với rà soát và bảo vệ khôi phục hiện có không thay đổi.
- Git và Bằng chứng dùng chung một vị trí bảng bên hiển thị. Rà soát các thay đổi của tôi mở lộ trình rà soát diff rõ ràng hiện có. Khuyến cáo Commit không chặn thao tác báo cáo dữ kiện đã ghi nhận và phạm vi chưa xác minh; không quét mới trong hộp xác nhận, chứng minh phạm vi từng đoạn diff hay thực thi chính sách bàn giao.
- Thêm các mô phỏng tùy chọn có hướng dẫn và nhãn rõ ràng về mã thay đổi và kỳ vọng kiểm thử thay đổi, không gọi mô hình, sửa dự án hay lưu quyết định. Tiếp tục hỗ trợ cả mười tám ngôn ngữ, bốn giao diện và các lệnh bằng chứng cục bộ hiện có.
- Hoàn tác và Tua lại có khôi phục tệp hiện từ chối toàn bộ thao tác khi cần khôi phục một lần xóa đã được ghi nhận trước đó nhưng tệp thay thế bị loại trừ theo quy tắc ảnh chụp hiện tại. Tệp thay thế, các tệp khác, cuộc trò chuyện và lịch sử điểm kiểm tra được giữ nguyên; di chuyển tệp cản trở sang nơi khác cho phép khôi phục.

## [0.2.2-win.2] - 2026-12-31

- Phê duyệt liên kết với đánh giá nay chờ ghi nhận ban đầu có giới hạn về không gian làm việc và yêu cầu quan sát đầy đủ, nhất quán lúc bắt đầu, kết thúc và niêm phong. Đầu vào mô hình, không gian làm việc được quan sát và phạm vi niêm phong vẫn tách biệt; bằng chứng thiếu hoặc thay đổi khiến phê duyệt bị từ chối.
- Quyết định cục bộ liên kết bản niêm phong chính xác, đánh giá, dấu vân tay bằng chứng, thời gian UTC, nguồn thao tác cục bộ và bản ghi tư vấn. Danh tính người vận hành không được xác thực độc lập. Xác nhận một phát hiện không phải là xử lý phát hiện hay phê duyệt.
- Bổ sung CheckWash 0.13.2 gốc tùy chọn cho phạm vi Git sạch đã commit được chọn tường minh, cùng bộ chuyển đổi/nhập OffScript không phụ thuộc tác vụ. Kết quả vẫn mang tính tư vấn và cục bộ; kiểm tra chưa hoàn chỉnh chặn phê duyệt, và không có phát hiện không chứng minh mục tiêu thực sự đã được kiểm tra.
- Bộ cập nhật Windows liên kết ghi chú phát hành với phiên bản đích thực tế, hiển thị nội dung đầy đủ bằng ngôn ngữ liên quan và thông tin chung dưới dạng văn bản dễ đọc, không thực thi, đồng thời phân biệt rõ phiên bản đã cài đặt và đã tải xuống. Các biện pháp bảo vệ hiện có về ký, Hoàn tác và cùng tồn tại được giữ nguyên.

## [0.2.2-win.1] - 2026-12-30

- Chuyển nền sang Microsoft FreeHand 0.2.2 Preview. Bao gồm kết quả công cụ đã lưu, xử lý kết nối và đăng nhập tốt hơn, cải tiến terminal và bản sửa lỗi bảo mật upstream. Giữ nguyên hồ sơ DG độc lập, định danh và hành vi Delivery Guard tùy chọn.
- Thêm tiếng Trung phồn thể, tiếng Indonesia, tiếng Thổ Nhĩ Kỳ, tiếng Ukraina và tiếng Việt. Giao diện, điều khiển Windows gốc, hướng dẫn, lịch sử phát hành, khả năng tiếp cận và hình minh họa chào mừng viết tay hỗ trợ 18 ngôn ngữ, vẫn giữ tiếng Hebrew và tiếng Hà Lan.
- Ảnh chụp trạng thái bỏ qua các tệp tải xuống dở phổ biến và tệp riêng lẻ trên 10 MiB. Ngân sách nội dung thay đổi 100 MiB áp dụng cho toàn bộ lượt và thiếu dung lượng đĩa có thể ngăn chấp nhận điểm kiểm tra. Lịch sử giới hạn 100 điểm kiểm tra mỗi phiên và hết hạn sau 30 ngày không có ranh giới mới được ghi nhận.
- DG giữ việc chấp nhận handle đã xác minh, bảo vệ đường dẫn bị bỏ qua và ngăn tiết lộ, kiểm tra khôi phục lịch sử và khôi phục từ nội dung đã chuẩn bị. Điểm kiểm tra bị loại bỏ hoặc hết hạn không phải điểm đã được sử dụng thành công; phạm vi bảo vệ không đủ phải từ chối tua lại có khôi phục tệp trước khi thay đổi tệp hoặc lịch sử cuộc trò chuyện.
- Tua lại chỉ cuộc trò chuyện không đợi quét tệp. Thoát hoàn toàn theo yêu cầu sẽ giữ bản nháp và dừng dịch vụ rảnh; công việc hoặc terminal đang chạy ngăn thao tác đó. Khay hệ thống gốc, bộ cập nhật và định danh cài đặt riêng của DG được giữ nguyên.
- Tính toàn vẹn phê duyệt Delivery Guard, liên kết đánh giá, độ tin cậy lần đầu, xác nhận tư vấn và tích hợp thử nghiệm vẫn là các luồng công việc riêng; bản phát hành này không tuyên bố đã sửa chúng.

## [0.2.1-win.1] - 2026-12-30

- Chuyển nền sang Microsoft FreeHand 0.2.1 Preview. Freehand DG giữ thư mục dữ liệu Windows riêng, menu gốc, luồng cập nhật, chín ngôn ngữ và các giới hạn Delivery Guard hiện có.
- Thêm tiếng Hàn, tiếng Bồ Đào Nha Brazil, tiếng Ba Lan và tiếng Hà Lan vào chín ngôn ngữ hiện có. Giao diện, menu và hộp thoại Windows gốc, nhãn trợ năng, hướng dẫn, lịch sử phát hành và khẩu hiệu chào mừng viết tay nay hỗ trợ 13 ngôn ngữ. Bộ chọn ngôn ngữ luôn hiện tên bản ngữ theo sau là tên tiếng Anh.
- Hoàn tác và tua lại có khôi phục tệp bảo vệ các tệp bị bỏ qua đã tồn tại khi quy tắc bỏ qua Git hoặc nhánh thay đổi. Đầu ra Thay đổi mặc định không tiết lộ nội dung của chúng. Điểm kiểm tra lịch sử thiếu bằng chứng giữ nguyên tệp chưa rõ hoặc từ chối khôi phục; thiếu bản ghi kết thúc lượt sẽ từ chối khôi phục. Sao lưu tệp và kiểm tra thay đổi đề xuất trước khi khôi phục.
- Khôi phục tệp bị từ chối trước khi thay đổi tệp hoặc lịch sử cuộc trò chuyện nếu điểm kiểm tra hoặc nội dung đã lưu cần thiết không khả dụng. Điểm kiểm tra có thể phụ thuộc vào các đối tượng Git trong dự án có thể biến mất khi dọn kho; chúng không phải bản sao lưu.
- Ghi nhận không gian làm việc phát hiện trạng thái Git hoặc danh mục tệp không nhất quán sẽ chưa được xác minh. Bằng chứng đánh giá chưa hoàn chỉnh, lỗi thời hoặc khác biệt vẫn không thể phê duyệt. Bản phát hành an toàn này không hứa cải thiện tỷ lệ phê duyệt lần đầu hoặc xác thực độc lập danh tính người vận hành.
- Thời gian chờ điểm kiểm tra Windows giới hạn ở 10 giây. Điểm kiểm tra hoàn tất được sử dụng hợp lệ trong lần khôi phục thành công không còn ngăn lần Hoàn tác lành mạnh tiếp theo. Nếu không thể hoàn tất lịch sử khôi phục, từ chối khôi phục tệp thêm; tệp hoặc lịch sử cuộc trò chuyện có thể đã thay đổi. Kiểm tra không gian làm việc và lịch sử trước khi hoàn tác thêm; không lặp lại khôi phục.
- Push thường nhắm tên nhánh hiện tại trên remote đã chọn, kể cả khi nhánh theo dõi một nhánh có tên khác. Các cài đặt upstream hoặc theo dõi rõ ràng được tôn trọng. Xác nhận push và pull request hiển thị chính xác đích push, còn Pull hiển thị nhánh được theo dõi.

## [0.2.0-win.2] - 2026-12-28

- Thêm tiếng Pháp, Đức, Ý, Nhật, Nga và Tây Ban Nha bên cạnh tiếng Anh, Hebrew và Trung giản thể. Chọn ngôn ngữ trong Cài đặt → Giao diện. Tiếng Hebrew giữ bố cục từ phải sang trái; các ngôn ngữ khác dùng bố cục từ trái sang phải. Bộ chọn ngôn ngữ luôn dùng tên bản ngữ theo sau là tên tiếng Anh, bất kể ngôn ngữ hiện hành.
- Bản địa hóa giao diện ứng dụng, menu Windows, khay hệ thống, hộp thoại, bộ cập nhật và tin nhắn Delivery Guard bằng cả chín ngôn ngữ, gồm tin nhắn động có số lượng và tên tệp. Lệnh nguyên văn, dữ liệu dự án, định danh và dấu vân tay bằng chứng giữ nguyên; chọn ngôn ngữ không thay đổi mô hình đã chọn hoặc ủy quyền công việc.
- Khẩu hiệu chào mừng dùng hình minh họa SVG viết tay hoặc thư pháp phù hợp hệ chữ, khớp nội dung website trong cả chín ngôn ngữ và bốn chủ đề. Hình minh họa được đóng gói cục bộ, không cần cài phông hoặc yêu cầu phông từ xa.
- Gồm hướng dẫn bản địa hóa đầy đủ và lịch sử Có gì mới bằng cả chín ngôn ngữ. Trợ giúp → Hướng dẫn Freehand DG (F1) mở hướng dẫn cho ngôn ngữ đã chọn; nếu thiếu hướng dẫn, ứng dụng thông báo dùng tiếng Anh thay vì giả vờ đã dịch. Changelog Markdown bản địa hóa bổ sung cho changelog tiếng Anh chuẩn.
- Vẫn dựa trên Microsoft FreeHand v0.2.0 Preview. Cần Git for Windows; thư mục dữ liệu Freehand DG độc lập (%USERPROFILE%\.freehand-dg), định danh ứng dụng, bộ cập nhật chính thức và chính sách Delivery Guard 0.3.0 không thay đổi. Delivery Guard là tùy chọn, mặc định tắt. Trình cài đặt vẫn chưa ký cho đến khi Azure Artifact Signing được xác thực và hoạt động.
- Cài đặt mới theo người dùng dùng %LOCALAPPDATA%\Programs\freehand-dg, tách biệt với Microsoft FreeHand. Setup giữ đường dẫn nâng cấp chuyên biệt hợp lệ, từ chối đích đã bị chiếm hoặc trộn lẫn và tiến trình DG đang hoạt động, và có thể thay thế đăng ký win.1 bị thiếu đã xác minh mà không xóa hồ sơ dữ liệu nào.
- Biểu tượng F dải ruy băng có khiên được phóng to để khớp chiều cao F FreeHand gốc trong thanh bên, màn hình chào mừng và hoạt ảnh khởi động, vẫn giữ chuyển tiếp mượt.
- Tăng cường ghi công ADADP AI LTD cho Delivery Guard gốc, cải tiến Windows, bản địa hóa và đóng góp tài liệu. Bản phân phối mã nguồn và đã cài đặt giữ thông báo MIT của cả Microsoft và ADADP; ghi công hiển thị được khuyến nghị là tự nguyện. Điều khoản MIT và quyền bên thứ ba không thay đổi.

## [0.2.0-win.1] - 2026-12-27

Dựa trên [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Quan trọng khi nâng cấp: Freehand DG 0.2.0-win.1 dùng `%USERPROFILE%\.freehand-dg`, riêng với `%USERPROFILE%\.freehand` của Microsoft FreeHand. Nâng cấp từ bản DG cũ sẽ bắt đầu hồ sơ dữ liệu mới trừ khi thư mục chính mới đã tồn tại. Cuộc trò chuyện, bản nháp, kỹ năng, cài đặt và dữ liệu đăng nhập cũ không bị chuyển hoặc xóa. Chỉ ngôn ngữ và chủ đề máy tính đã lưu của bạn được chuyển sang thư mục chính DG mặc định nếu thư mục chưa tồn tại; không ghi đè cài đặt thư mục mới đã có và hồ sơ ghi đè tường minh. Danh sách cuộc trò chuyện trống không có nghĩa dữ liệu bị mất. Giữ thư mục cũ và bản sao lưu. `FREEHAND_HOME` tường minh ghi đè mặc định; đừng trỏ hai phiên bản đến cùng thư mục dữ liệu. Trước khi nâng cấp, xuất cuộc trò chuyện HTML và báo cáo bằng chứng niêm phong riêng để tham khảo, và sao lưu hồ sơ cũ. Không có nhập tự động. Xem hướng dẫn để quay lại an toàn.
- Chuyển nền sang Microsoft FreeHand v0.2.0 Preview. Giữ định danh ứng dụng máy tính DG độc lập, bộ cập nhật, giao diện Anh/Hebrew và bốn chủ đề. Vẫn cần Git for Windows; terminal dùng ConPTY gốc upstream thay cho pywinpty.
- Delivery Guard 0.3.0 vẫn tùy chọn, mặc định tắt, với Review có giới hạn, Work/Verify trực tiếp xác định và bằng chứng cục bộ. Suy luận Persistent không được hỗ trợ cho Review có giới hạn. Làm mới bộ nhớ đệm Anthropic trả phí vẫn mặc định tắt và bị loại khỏi Delivery Guard.
- Điều hòa phát hiện cuộc trò chuyện Windows, Thay đổi và Hoàn tác trong không gian làm việc, Git, tệp đính kèm, mức sẵn sàng chào mừng, bản địa hóa, công cụ hỗ trợ máy tính và thay đổi bảo mật upstream. Sửa hai khẳng định kiểm thử bằng chứng luôn đúng. Hình minh họa chào mừng tiếng Hebrew dùng Gveret Levin với AI theo thứ tự trái sang phải.
- Chưa ký cho đến khi Azure Artifact Signing được xác thực và hoạt động. OffScript vẫn là thử nghiệm riêng; bản địa hóa rộng hơn là luồng công việc riêng.

## [0.1.6-win.4] - 2026-12-24

Dựa trên Microsoft FreeHand v0.1.6.

- Trang chào mừng cuộc trò chuyện mới hiển thị khẩu hiệu hai dòng "Give your AI agents a free hand." / "Keep the final say." bằng chữ chuyển màu hiện có. Tiếng Hebrew hiện "תנו לסוכני ה־AI שלכם יד חופשית." / "המילה האחרונה היא שלכם.", và việc đổi ngôn ngữ sẽ đổi chữ.
- Tệp Windows Setup nay là `Freehand-DG-Windows-<version>-x64-Setup.exe`, cùng tệp `.blockmap` tương ứng. Bộ cập nhật 0.1.6-win.3 chấp nhận cả tên này và tên cũ `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Nâng cấp lên 0.1.6-win.4: 0.1.6-win.3 tự cập nhật lên 0.1.6-win.4. 0.1.6-win.2 trở về trước không thể tự cập nhật qua việc đổi tên Setup: chạy `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` thủ công (nâng cấp tại chỗ giữ thư mục và cài đặt hiện có), hoặc cập nhật lên 0.1.6-win.3 trước rồi để tự cập nhật. Bản dựng Windows kiểm thử cả hai nâng cấp thủ công tại chỗ, từ 0.1.6-win.3 lên 0.1.6-win.4 và từ 0.1.6-win.2 lên 0.1.6-win.4, với bản nháp và tùy chọn máy tính được tạo trước Setup và kiểm tra sau đó. Định danh ứng dụng, thư mục hồ sơ, tên tệp thực thi và trình gỡ cài đặt, thư mục cài đặt và Publisher không thay đổi.
- Delivery Guard thêm các lệnh bằng chứng tùy chọn, được gọi tường minh (`/adadp-delivery-guard DG/1 evidence=...`). Chúng chạy cục bộ, xác định, không bao giờ gọi mô hình và giữ chấp nhận ở HOLD.
- `evidence=seal` ghi nhận dấu vân tay SHA-256 của yêu cầu, phiên bản đã đánh giá (Git commit, thay đổi cây làm việc và các tệp liệt kê), phạm vi và các mục loại trừ. Với `"review": "<run>"`, lệnh liên kết biên nhận đánh giá Delivery Guard và ghi ID biên nhận, dữ liệu đầu vào đánh giá chính xác và kết quả đánh giá từ máy chủ (bằng chứng đánh giá đã liên kết). Không có biên nhận đánh giá, lệnh ghi nhận trạng thái độc lập và kết quả máy chủ là `CAPTURED`, không bao giờ là `FINISHED`. Kết quả máy chủ và quyết định con người được ghi riêng; `evidence=approve` ghi nhận quyết định của bạn và từ chối phê duyệt bằng chứng lỗi thời.
- `evidence=status` và các biên nhận bằng chứng sau đó đánh dấu bằng chứng lỗi thời khi commit, thay đổi cây làm việc, tệp đã đánh giá hoặc yêu cầu khác nội dung đã niêm phong.
- `evidence=export` ghi **báo cáo cục bộ sẵn sàng cho PR** (Markdown) liên kết commit đã niêm phong, có nhãn pull request khi bạn cung cấp số. Đây không phải tích hợp GitHub PR Artifacts: không tải lên hoặc ghi gì lên GitHub. Che bí mật và đường dẫn cục bộ theo khả năng tốt nhất, nên xem trước báo cáo (`{"preview": true}`, hoặc **Xuất...** trong ngăn) và kiểm tra trước khi chia sẻ.
- `evidence=checkwash` chạy **kiểm tra tính toàn vẹn kiểm thử cục bộ (thử nghiệm)** tùy chọn: kiểm thử bị bỏ qua, khẳng định hiển nhiên hoặc luôn đúng, khẳng định bị xóa hoặc làm yếu, thay giá trị mong đợi trong khẳng định (ví dụ `0042` thành `42`) và các kiểm thử không có khẳng định. Kết quả là `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` hoặc `INCOMPLETE`; không có phát hiện không chứng minh kiểm thử đúng, và tích hợp CheckWash thực chưa được đánh giá.
- `evidence=offscript` đính kèm bản ghi OffScript tùy chọn do người vận hành cung cấp cùng SHA-256, liên kết commit và kết quả đạt/không đạt, và đánh dấu lỗi thời khi thuộc commit khác. Đây là bản ghi tùy chọn do người vận hành cung cấp; nguồn gốc không được xác minh độc lập. Bản thân OffScript không chạy; bộ chuyển đổi hoãn đến win.5. Không đóng gói tập dữ liệu bên ngoài.
- Máy chủ quan sát trạng thái không gian làm việc (Git `HEAD`, mã băm thay đổi cây làm việc và mã băm tệp dự án) vào khoảng thời điểm bắt đầu đánh giá Delivery Guard và lần nữa khi kết thúc. Ghi nhận chạy trong nền, ngoài thời hạn Delivery Guard: không trì hoãn khởi động bộ hẹn giờ, hủy đánh giá hoặc hiện biên nhận hết thời gian. Đây là trạng thái không gian làm việc do máy chủ quan sát, tách riêng với văn bản thực sự được đánh giá (đầu vào đánh giá chính xác gửi đến mô hình, ghi trên biên nhận đánh giá). Khi `evidence=seal` liên kết biên nhận đó, so sánh trạng thái dự án lúc niêm phong với ảnh chụp tại thời điểm đánh giá. Nếu dự án thay đổi giữa đánh giá và niêm phong (ví dụ đã đánh giá phiên bản A và tệp đổi thành B trước khi niêm phong), bản niêm phong được đánh dấu **khác với bản đánh giá**: vẫn lỗi thời, không hiện là hiện hành cho đánh giá đó và không thể được phê duyệt là đánh giá hoàn tất của phiên bản đó. Nếu trạng thái do máy chủ quan sát lúc bắt đầu hoặc kết thúc đánh giá bị thiếu, không khả dụng hoặc chưa hoàn tất lúc niêm phong, liên kết chưa được xác minh và bằng chứng không hoàn chỉnh. Ghi nhận đầu đánh giá chỉ được tính là trạng thái tại thời điểm đánh giá nếu đã hoàn tất trước khi gửi đánh giá đến mô hình: máy chủ ghi thời gian ghi nhận tương đối với thời điểm gửi và kết thúc, và ghi nhận hoàn tất muộn hơn (ví dụ sau khi đánh giá đã xong) là quan sát trễ, không bao giờ là trạng thái đánh giá đã xác minh, nên liên kết chưa xác minh và từ chối phê duyệt như đánh giá hoàn tất của phiên bản đó. Văn bản chính xác đã gửi vẫn được liên kết độc lập. Ngăn và báo cáo phân biệt **văn bản thực sự được đánh giá** (gửi đến mô hình), **trạng thái không gian làm việc do máy chủ quan sát** quanh lúc đánh giá và **trạng thái dự án lúc niêm phong** (ghi nhận sau đó, khi niêm phong bằng chứng).
- Chính sách phê duyệt (từ chối an toàn): từ chối phê duyệt khi bản niêm phong lỗi thời, khác với đánh giá hoặc chưa hoàn chỉnh và khi kiểm tra tư vấn ghi nhận mới nhất (kiểm tra tính toàn vẹn kiểm thử cục bộ) chưa hoàn chỉnh, cho đến khi chạy lại kiểm tra mà không còn chưa hoàn chỉnh. Kiểm tra tư vấn chưa từng chạy không cản trở phê duyệt. Kiểm tra tư vấn chưa hoàn chỉnh vẫn được đánh dấu chưa hoàn chỉnh khi làm mới trạng thái. Phê duyệt luôn là quyết định của con người.
- Lưu báo cáo yêu cầu `expected_digest`, SHA-256 của báo cáo xem trước. Nếu bằng chứng đã đổi kể từ lúc xem trước, từ chối lưu, không ghi gì, và phải xem trước báo cáo lần nữa; tệp lưu có chính xác các byte xem trước.
- **Xem bằng chứng** trên biên nhận mở bản niêm phong riêng của biên nhận; trên biên nhận đánh giá mở bản niêm phong mới nhất liên kết đánh giá đó. Mỗi yêu cầu và xác nhận ngăn gắn với cuộc trò chuyện và bản niêm phong hoặc đánh giá đã chọn, nên phản hồi trễ hoặc xác nhận sau khi chuyển cuộc trò chuyện, bản niêm phong hoặc đánh giá không bao giờ hiện hoặc đổi bằng chứng của cuộc trò chuyện hoặc lựa chọn khác. Trên biên nhận đánh giá chưa có niêm phong, **Xem bằng chứng** hiện **Không có bản niêm phong cho đánh giá này** và chọn sẵn đánh giá trong biểu mẫu niêm phong, thay vì hiện niêm phong không liên quan sau đó. Trước niêm phong đầu tiên, ngăn liệt kê biên nhận đánh giá mà niêm phong đầu tiên có thể liên kết.
- Bằng chứng từ chối an toàn: đọc Git thất bại hoặc tệp kiểm thử thiếu, không đọc được hoặc không phải UTF-8 được ghi là **chưa hoàn chỉnh** thay vì diff trống hoặc tệp bỏ qua; không thể phê duyệt bằng chứng chưa hoàn chỉnh. Tính lỗi thời của kết quả kiểm tra toàn vẹn kiểm thử so sánh cả mã băm cây làm việc được ghi và commit.
- Ngăn **Bằng chứng bàn giao** có thể thu gọn mở từ nút **Bằng chứng** trong tiêu đề cuộc trò chuyện hoặc **Xem bằng chứng** trên biên nhận Delivery Guard. Ngăn giữ cuộc trò chuyện hiển thị bên cạnh bằng tiếng Anh và Hebrew trong cả bốn chủ đề. Nó cho biết bằng chứng hiện hành, lỗi thời hay chưa hoàn chỉnh, hiển thị kết quả máy chủ riêng với quyết định của bạn (chờ, phê duyệt hoặc từ chối), giữ dấu vân tay và phạm vi dưới **Dấu vân tay và chi tiết phạm vi**, và cung cấp kiểm tra tư vấn, **Kiểm tra trạng thái hiện tại**, **Bản niêm phong mới...**, **Ghi nhận phê duyệt...**, **Từ chối...** và **Xuất...**. Trò chuyện thông thường và lệnh bằng chứng nhập vẫn hoạt động như trước; phê duyệt luôn là quyết định của con người.

## [0.1.6-win.3] - 2026-12-24

Dựa trên Microsoft FreeHand v0.1.6.

- Setup hiện hình dải ruy băng Freehand DG: trang chào mừng và hoàn tất dùng thanh bên Freehand DG, các trang trình hướng dẫn khác dùng tiêu đề Freehand DG, và Setup cùng trình gỡ cài đặt mang biểu tượng dải ruy băng. Tiêu đề trình hướng dẫn, các trang và tên hiển thị đã cài đặt đều là Freehand DG.
- Cài đặt mới theo người dùng nay mặc định tại `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Cài đặt hiện có giữ thư mục đã ghi (ví dụ `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` từ 0.1.6-win.2) và nâng cấp tại chỗ.
- Định danh ứng dụng, thư mục hồ sơ, tên tệp thực thi, tên trình gỡ cài đặt, tên tệp Setup và luồng cập nhật không đổi, nên cài đặt hiện có giữ dữ liệu và lối tắt.
- Bộ cập nhật chấp nhận trình cài đặt dưới cả tên công bố `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` và `Freehand-DG-Windows-<version>-x64-Setup.exe`, và từ chối tên khác. Bản phát hành này vẫn công bố tên hiện có.
- Delivery Guard Review chấp nhận đăng nhập ChatGPT đã lưu, có thể làm mới trong bản xem trước ngoại tuyến, khớp với Cài đặt. Gửi tường minh gia hạn token truy cập hết hạn hoặc thiếu; nếu gia hạn thất bại, đánh giá dừng với HOLD và yêu cầu thử lại hoặc đăng nhập lại.
- Đánh giá giữ kết nối và tài khoản hiện trong bản xem trước. Đăng xuất, đổi tài khoản hoặc thay cấu hình kết nối giữa xem trước và Gửi dừng với HOLD thay vì dùng thông tin xác thực khác.
- Thay đổi đăng nhập ChatGPT và gia hạn token từ trò chuyện thông thường và Delivery Guard được thực hiện tuần tự, nên gia hạn không bao giờ khôi phục tài khoản đã đăng xuất hoặc sử dụng cùng token làm mới hai lần.
- Trình cài đặt Windows vẫn chưa được ký cho đến khi Microsoft Azure Artifact Signing được xác thực và xác minh.

## [0.1.6-win.2] - 2026-12-22

Dựa trên Microsoft FreeHand v0.1.6. Freehand DG là phiên bản Windows được duy trì độc lập.

- Kho lưu trữ và bộ cập nhật chính thức chuyển sang `adadp/freehand-dg`. Định danh cài đặt, đường dẫn hồ sơ và tên tài sản Setup không đổi khi nâng cấp.
- Cài đặt mới cung cấp tùy chọn thiết lập Git for Windows, không đánh dấu sẵn. Cần Git và Git Bash; cập nhật và cài im lặng không bao giờ khởi tạo tải Git.
- Hướng dẫn tiếng Anh và Hebrew giải thích lựa chọn Git Setup được khuyến nghị.
- Khôi phục chữ Microsoft FreeHand và hoạt ảnh nét bút gốc, chuyển sang hình dải ruy băng và chữ Freehand DG.
- Nhập lệnh gạch chéo Delivery Guard mở trợ giúp lệnh mà không gửi; có thể đặt tên và lưu cuộc trò chuyện mới trước khi gửi.
- Khiên Delivery Guard mở ở Probe không suy luận. Trình soạn thảo hiển thị tuyến thực tế và xem xét tường minh nội dung sẽ gửi.
- Biên nhận máy chủ có cấu trúc và thao tác Đánh giá diff đã chọn tường minh phân biệt bằng chứng cục bộ với đầu ra mô hình.
- Git giữ tệp đã chọn khi làm mới; Thay đổi điểm kiểm tra được phân biệt với thay đổi Git, gồm trạng thái không khả dụng và trống.
- Nhãn sao chép và di chuyển rõ ràng hơn, giữ nguyên ngữ nghĩa dự án và tệp.
- Freehand DG có biểu tượng dải ruy băng và định danh hiển thị mới, giữ định danh cài đặt hiện có và chuyển các lối tắt được quản lý đủ điều kiện mà không ghi đè liên kết không liên quan.

## [0.1.6-win.1] - 2026-12-20

Dựa trên [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Đây là bản chuyển sang Windows không chính thức; không công bố v0.1.5-win.9 riêng.

- Giữ tăng cường thông tin xác thực, chuyển hướng, Git và phụ thuộc upstream v0.1.6 đồng thời giữ cách ly ảnh chụp trạng thái Windows.
- Delivery Guard 0.3.0 vẫn mặc định tắt, với Probe tường minh, Review có giới hạn và Work cùng Verify trực tiếp xác định.
- Làm mới bộ nhớ đệm Anthropic trả phí mặc định tắt trên Windows. Các phiên thông thường có thể bật qua cấu hình; lượt có bảo vệ không bao giờ dùng.
- Thay đổi, Hoàn nguyên tệp riêng lẻ và Hoàn tác giữ cuộc trò chuyện đang hoạt động và phân biệt lỗi làm mới với danh sách trống.
- Mức sẵn sàng kết nối và làm mới nền giữ điều hướng dự án đang chờ; Giao diện cập nhật khi chuyển giữa tiếng Anh và Hebrew.
- Gồm menu ngữ cảnh Windows, thanh cuộn mảnh nhất quán và hướng dẫn tiếng Anh, Hebrew cập nhật.

### Đã sửa
- **Cập nhật phần mềm.** Ngăn ghi chú phát hành dùng thanh cuộn mảnh chung, cách cạnh thẻ bo tròn. Giữ vị trí cuộn khi tải xuống tiến hành.
- Khiên Delivery Guard bên cạnh Đính kèm mở bảng có ví dụ, giới hạn và Sao chép hoặc Chèn an toàn cho bản nháp. Không bao giờ gửi tin nhắn.
- Sửa vị trí biên nhận Guard qua các trang lịch sử và phản chiếu điều khiển ảnh và Git trong tiếng Hebrew.
- Mở thư mục làm việc hiển thị thư mục làm việc của cuộc trò chuyện hiện tại trong Windows File Explorer.
- Cuộc trò chuyện bạn đặt tên hoặc ghim được giữ trong lịch sử và có thể tìm mà không gửi tin nhắn. Điều này cũng áp dụng cho tên đã lưu hiện có.
- Thay đổi Git hiển thị văn bản chưa theo dõi trực tiếp và giữ lựa chọn tệp cùng diff gần nhất.
- Lưu bản sao, Sao chép dự án và Chuyển đã xác nhận chấp nhận đường dẫn ổ đĩa Windows tuyệt đối, gồm khoảng trắng và tiếng Hebrew.

## [0.1.5-win.8] - 2026-12-15

Vẫn dựa trên FreeHand v0.1.5. Bản phát hành này sửa kiểu và bố cục thanh cuộn.

### Đã sửa
- **Thanh cuộn.** Thanh cuộn mảnh, không nút mũi tên nay hiển thị toàn ứng dụng và cửa sổ riêng, không chỉ Cài đặt. Chủ đề tương phản Windows giữ thanh cuộn gốc.
- **Có gì mới.** Thanh cuộn chi tiết sát cạnh cửa sổ, có thêm khoảng cách giữa danh sách phát hành và thanh cuộn.

## [0.1.5-win.7] - 2026-12-15

Vẫn dựa trên FreeHand v0.1.5. Bản phát hành điều chỉnh nhỏ: kho nay nằm trong tổ chức `adadp`, cửa sổ Có gì mới mở qua cập nhật là cửa sổ đầy đủ, và thanh cuộn giống nhau ở mọi nơi.

### Đã thay đổi
- **Nơi lưu trữ mới.** Kho chuyển từ `saharben/freehand-windows` sang [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). README, hướng dẫn, Giới thiệu, thông báo trình cài đặt và địa chỉ cập nhật trỏ tới đó; bản đã cài vẫn tìm thấy cập nhật vì GitHub chuyển hướng địa chỉ cũ và ID ứng dụng (`io.github.saharben.freehand-windows`) được cố ý giữ nguyên, nên Windows vẫn nhận cập nhật là cùng ứng dụng.
- **Có gì mới sau cập nhật.** Nay giống cửa sổ **Trợ giúp → Có gì mới**: mọi bản phát hành liệt kê bên trái, bản mới nhất được chọn, cùng giao diện. Trước đây chỉ hiện các bản từ phiên bản cũ và không có danh sách.
- **Thanh cuộn.** Mọi thanh cuộn trong ứng dụng và cửa sổ riêng (Có gì mới, hướng dẫn, Giới thiệu, cửa sổ cập nhật) nay giống thanh cuộn mảnh, nhẹ nhàng của điều hướng Cài đặt, không có nút mũi tên, trong mọi chủ đề.
- Kiểm thử: kiểm thử Giới thiệu, hướng dẫn, cập nhật, ngôn ngữ và cửa sổ Có gì mới theo chủ sở hữu mới và cửa sổ duy nhất.

## [0.1.5-win.6] - 2026-12-12

Vẫn dựa trên FreeHand v0.1.5. Bản phát hành tăng cường bảo mật: siết chặt các nơi Freehand xử lý đầu vào không đáng tin, và chỉnh tài liệu bảo mật và cập nhật. Không thêm tính năng.

### Bảo mật
- **Máy chủ MCP (từ xa).** Máy chủ MCP từ xa không còn gửi thông tin xác thực của bạn tới nơi khác. Địa chỉ tin nhắn và mọi chuyển hướng phải ở origin (giao thức, máy chủ và cổng) bạn cấu hình, từ chối địa chỉ có tên người dùng hoặc mật khẩu nhúng, và kết nối mang thông tin xác thực phải dùng HTTPS (HTTP thuần chỉ chấp nhận địa chỉ cục bộ như `localhost`). Áp dụng cho cả truyền tải HTTP dạng luồng và SSE cũ. Thông báo lỗi và nhật ký cài đặt không lặp lại địa chỉ, tiêu đề hoặc giá trị bí mật.
- **Thêm máy chủ MCP chỉ hỏi một lần và thực hiện đúng nội dung đó.** Cài đặt chính xác nội dung xác nhận hiển thị: nếu chi tiết thay đổi sau khi bạn đánh giá, từ chối cài đặt và bạn đánh giá lại. Mục danh mục được dùng là phiên bản đã hiển thị.
- **Tệp lưu trữ kỹ năng.** Nhập kỹ năng nghiêm ngặt hơn: tên Windows xử lý đặc biệt (tên thiết bị dành riêng, dấu chấm hoặc khoảng trắng cuối, luồng dữ liệu thay thế, tên ngắn `~1`, `.git`), mục chỉ khác chữ hoa/thường hoặc dạng Unicode, xung đột tên tệp và thư mục, liên kết và mục đặc biệt, và thư mục kỹ năng đã cài là liên kết hoặc reparse point đều bị từ chối trước khi giải nén gì. Bản xem trước hết hạn, và nếu thay kỹ năng đã cài thất bại thì giữ kỹ năng gốc.
- **Bí mật Windows.** Bí mật lưu trong Windows Credential Manager. Kho lưu tệp văn bản thuần trên Windows nay chỉ hoạt động khi kiểm thử yêu cầu tường minh (`FREEHAND_SECRET_STORE=file` cùng `FREEHAND_TEST_FILE_SECRETS=1`); nếu không Freehand thông báo và chỉ cách chuyển, và không bao giờ thay hoặc xóa `secrets.json` hiện có.
- **Cập nhật.** Siêu dữ liệu cập nhật phải mô tả chính xác một trình cài đặt có tên mong đợi, kích thước và SHA-512 hợp lệ; không cung cấp nội dung khác. Nếu kiểm tra sau thất bại, bản cập nhật đã cung cấp trước đó không còn tải từ dữ liệu chưa kiểm tra.

### Đã thay đổi
- **Kiểm tra phát hành.** Bản dựng từ chối `latest.yml` hoặc `SHA256SUMS.txt` không đúng chính xác nội dung công bố và phát hành chính thức chỉ có thể chạy từ nhánh mặc định (bộ theo dõi upstream hàng ngày vẫn hoạt động).
- **Tài liệu.** README, Hướng dẫn Freehand (tiếng Anh và Hebrew), SECURITY.md, thông báo bản dựng không chính thức của trình cài đặt và ghi chú phát hành nay nói rõ trình cài đặt và cập nhật chưa ký (checksum chứng minh tính toàn vẹn, không phải người công bố), lệnh tác nhân chạy với quyền tài khoản của bạn không trong sandbox, cách cập nhật tự động hoạt động và có thể báo cáo lỗ hổng riêng tư.
- Kiểm thử: kiểm tra origin MCP, chuyển hướng và thông tin xác thực qua máy chủ cục bộ, liên kết và che dữ liệu bản xem trước MCP, kiểm thử tệp lưu trữ và thay thế kỹ năng, siêu dữ liệu và trạng thái bộ cập nhật, và `scripts/verify-release.test.js` (nay thuộc kiểm thử script bản dựng).

## [0.1.5-win.5] - 2026-12-12

Vẫn dựa trên FreeHand v0.1.5. Một thay đổi nhỏ cho ứng dụng (kiểm tra cập nhật nay mỗi giờ), còn lại là bản phát hành hậu trường về cách chuẩn bị, kiểm tra và công bố bản dựng Windows.

### Đã thay đổi
- **Tìm cập nhật mỗi giờ khi Freehand đang mở** (trước đây bốn giờ), để phiên bản mới hiện mà không khởi động lại ứng dụng. Kiểm tra âm thầm đầu tiên vẫn sau 15 giây khởi động, và khi máy tính thức dậy cũng kiểm tra nếu lần cuối cách một giờ. Kiểm tra tuân công tắc **kiểm tra tự động**, không chồng lấn kiểm tra hoặc tải, dừng hẳn khi đã tải cập nhật đang chờ (thông báo **Khởi động lại để cập nhật** hiện một lần, không lặp), im lặng khi ngoại tuyến rồi thử lại giờ tiếp theo, và bộ hẹn giờ không giữ ứng dụng chạy. Bản cập nhật đã cung cấp (khi tắt tải tự động) vẫn trên màn hình qua lần kiểm tra sau. Khoảng thời gian là hằng số trong `overlay/desktop/windows/updater.js` (`EVERY_MS`) mà kiểm thử ghi đè.
- **Chuẩn bị mã nguồn.** Tệp bản chuyển cổng thêm nay nằm trong `overlay/` và một bản vá tích hợp nhỏ hơn thay đổi tệp upstream. `scripts/prepare-source.js` áp dụng nghiêm ngặt cả hai và từ chối đường dẫn overlay không an toàn trước khi sao chép gì: đường dẫn ngoài checkout, symlink, `.git` và tên ngắn 8.3 như `GIT~1`, tên thiết bị Windows (`CON`, `NUL`, `CONIN$`, `COM¹` và các tên khác, kể cả có khoảng trắng trước phần mở rộng), và tên chỉ khác chữ hoa/thường. Ngoài kiểm tra cập nhật trên, mã nguồn đã chuẩn bị giống bản dựng trước (cây win.4 là `888b1e1b2cf321c2d4785a171c6393a429a54b44` cho upstream v0.1.5; bản này là `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Kiểm tra trước và trong bản dựng.** Kiểm tra sơ bộ Linux nhanh chạy trước (ghi chú phát hành, chuẩn bị mã nguồn, kiểm tra cú pháp, kiểm thử script riêng). Bản dựng Windows sau đó dừng trừ khi bản sao thẻ upstream và cây chuẩn bị khớp chính xác với kiểm tra sơ bộ.
- **Công cụ dựng được ghim.** Ảnh runner Windows, Node.js, uv, Python và PyInstaller ghim phiên bản chính xác và phiên bản được in trong nhật ký.
- **Công bố.** Phát hành được tạo dạng nháp, tên, kích thước và SHA-256 mỗi tệp tải lên được kiểm tra đối chiếu tệp dựng, chỉ sau đó mới công bố và đánh dấu Latest. Lượt thất bại báo điều GitHub xác nhận về bản phát hành thay vì suy đoán, và không bao giờ ghi đè phát hành hoặc thẻ Git hiện có.
- **Bộ theo dõi upstream.** Tra cứu phát hành thất bại nay dừng lượt thay vì hiểu là "không có phát hành"; bản nháp còn sót lại dừng kiểm tra hàng ngày và mở (hoặc cập nhật) một issue theo dõi thay vì thất bại im lặng.
- Kiểm thử: kiểm tra mỗi giờ trong `tests/desktop_update_window_windows.js` (bộ hẹn giờ giả: khoảng cách, công tắc, không chồng lấn, bản tải xong dừng kiểm tra, lỗi im lặng, ngủ), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js` và `report-draft-issue.test.js` (với `gh` giả), và thêm trường hợp trong `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Vẫn dựa trên FreeHand v0.1.5.

### Đã thêm
- **Tùy chọn khởi động.** **Cài đặt → Chung → Khởi động** có hai công tắc, mặc định tắt và giữ cho lần khởi động tiếp: **Khởi động Freehand tối đa hóa** và **Khởi động Freehand toàn màn hình**. Không thể cùng áp dụng: bật một sẽ tắt tùy chọn kia, và nếu `state.json` chỉnh tay có cả hai, ưu tiên toàn màn hình. Cửa sổ vẫn được tạo ẩn theo màu chủ đề rồi hiện khi trang vẽ xong, đã tối đa hóa hoặc toàn màn hình, nên không lóe. F11 thoát toàn màn hình.
- **Cửa sổ Có gì mới**, theo mẫu hộp thoại Có gì mới của ADADP CAB. Tự mở ở lần khởi động đầu sau cập nhật (một lúc sau khi cửa sổ hiện) và từ **Trợ giúp → Có gì mới** (và Cài đặt → Giới thiệu → Có gì mới). Thiết kế giống Giới thiệu và cửa sổ cập nhật: theo chủ đề, phải sang trái trong tiếng Hebrew, không lóe, không nút Đóng (Esc và thanh tiêu đề đóng được).
  - Với mỗi phát hành kể từ phiên bản trước, liệt kê hai phần: **thay đổi của Freehand gốc** (ghi chú phát hành microsoft/FreeHand, hiện cùng bản đầu tiên dựa trên mỗi phiên bản upstream) và **thay đổi của bản Windows này**: thêm, đổi, sửa. Mở từ menu sẽ liệt kê mọi bản. Các phiên bản nằm trong cột cạnh ghi chú, như CAB.
  - Ghi chú là `whatsnew/releases.json` trong kho này, tiếng Anh và Hebrew, được sao vào ứng dụng khi dựng; `scripts/check-whatsnew.js` làm bản dựng thất bại nếu không khớp nhật ký thay đổi này.
  - Hộp đánh dấu chân trang **Hiện lại ở lần khởi động tiếp theo** tắt mỗi khi cửa sổ mở, như CAB. Đóng cửa sổ bằng cách nào cũng ghi rằng ghi chú phiên bản này đã được xem, nên chỉ hiện một lần; đánh dấu trước sẽ hiện lại lần khởi động tiếp.
  - Cài đặt không có bản ghi phiên bản cũ (0.1.5-win.3 không giữ) được xem là từ 0.1.5-win.3; cài mới không hiện gì.

### Đã thay đổi
- **Vị trí cửa sổ được giữ tốt hơn.** Vị trí lưu được kiểm tra với màn hình đang kết nối (cửa sổ trên màn hình đã rút mở ở màn hình chính, kích thước lớn hơn màn hình được thu lại), và khi đóng sẽ nhớ vị trí ở trạng thái cửa sổ thường, nên bỏ tối đa hóa hoặc thoát toàn màn hình sẽ đưa về vị trí cũ.
- **Hướng dẫn Freehand** (tiếng Anh và Hebrew) nay mô tả cài đặt cập nhật, cửa sổ và thông báo, bộ chọn mô hình, Giới thiệu, tùy chọn khởi động và Có gì mới.
- Kiểm thử: `tests/desktop_startup_windows.js` và `tests/desktop_whatsnew_windows.js` (hai tùy chọn và loại trừ nhau, vị trí lưu, khi Có gì mới hiển thị và tác dụng hộp đánh dấu, cửa sổ, ghi chú cả hai ngôn ngữ) và `scripts/check-whatsnew.test.js`. Kiểm thử nhanh trình cài đặt chụp hai công tắc mới, Có gì mới bằng tiếng Hebrew và Anh, và khởi động tối đa hóa và toàn màn hình (có phiên bản trước được ghi để Có gì mới tự mở).

## [0.1.5-win.3] - 2026-12-11

Vẫn dựa trên FreeHand v0.1.5.

### Đã thêm
- **Cập nhật như ứng dụng máy tính khác.** Freehand âm thầm kiểm tra phát hành mới khi khởi động và mỗi bốn giờ, tải nền rồi hiện thông báo nhỏ trên chân thanh bên: **Bản cập nhật đã sẵn sàng** với **Khởi động lại để cập nhật**. Cập nhật cài đặt (im lặng) khi bạn bấm hoặc khi thoát Freehand. Không có hộp thoại nào làm gián đoạn.
  - **Cài đặt → Chung → Cập nhật** có hai công tắc, bật mặc định và giữ cho lần khởi động tiếp: **Tự động kiểm tra cập nhật** và **Tự động tải cập nhật trong nền**. Khi tắt tải, thông báo **Có bản cập nhật** và cung cấp **Tải xuống**.
  - **Cửa sổ cập nhật.** **Trợ giúp → Kiểm tra cập nhật…**, **Kiểm tra cập nhật…** trong khay và **Kiểm tra cập nhật…** trong Cài đặt mở cửa sổ thiết kế như Giới thiệu, theo chủ đề và phải sang trái trong tiếng Hebrew, không lóe. Hiện đang kiểm tra, đã cập nhật, cập nhật với phiên bản và ghi chú (**Tải xuống**, **Để sau**, **Ghi chú phát hành**), tiến độ tải, **Khởi động lại để cập nhật**, hoặc lỗi với **Thử lại** và **Mở trang tải xuống**. Thay thế các hộp thông báo hệ thống của quy trình cũ, gồm phương án "cài đặt thủ công".
  - Trình cài đặt chỉ chạy khi dịch vụ cục bộ rảnh: được dừng trước (lưu bản nháp), vì trình cài đặt phải thay thế dịch vụ. Nếu tác vụ đang chạy, **Khởi động lại để cập nhật** báo điều đó và giữ cập nhật; thoát sẽ để lại lần sau.
  - Tìm bản phát hành đúng như trước (GitHub releases của kho này, `latest.yml`, SHA-512 trình cài đặt), nên 0.1.5-win.2 trở về trước nhận bản này qua quy trình cũ.
- Kiểm thử: `tests/desktop_update_window_windows.js` (công tắc và mặc định, lịch, mọi trạng thái, cài khi khởi động lại hoặc thoát chỉ khi dịch vụ rảnh, cửa sổ cập nhật và bản win.2 tìm thấy bản này). Kiểm thử nhanh Hebrew chụp cửa sổ cập nhật ở mỗi trạng thái bằng Anh và Hebrew, thông báo trang và công tắc, và kiểm tra việc tắt công tắc được giữ trong `state.json`.

### Đã sửa
- **Tiếng Hebrew: bộ chọn mô hình không có khoảng cách giữa biểu tượng và tên mô hình** (trong danh sách và chip trình soạn thảo). Biểu tượng bị quy tắc trái sang phải dành cho mã tác động, nên lề sai phía. Nay giữ khoảng cách theo cả hai chiều; tiếng Anh không thay đổi.

### Đã thay đổi
- **Giới thiệu rộng hơn (740 px) và không có nút Đóng.** Mọi dòng vừa đủ, không có một hai từ xuống dòng (mỗi câu tuyên bố miễn trừ một dòng), bằng tiếng Anh và Hebrew; cửa sổ có chiều cao phù hợp nội dung. `Esc` và nút đóng thanh tiêu đề đóng cửa sổ.
- Viết lại tuyên bố miễn trừ tiếng Hebrew để hai tên Latin không còn dính nhau trên dòng.

## [0.1.5-win.2] - 2026-12-11

Vẫn dựa trên FreeHand v0.1.5. Bản phát hành này tập trung giao diện.

### Đã sửa
- **Hướng dẫn Freehand không còn lóe trắng ở chế độ tối.** Cửa sổ hướng dẫn trước đây mở trắng rồi chuyển tối sau một giây. Nay mở ẩn, với màu nền chủ đề, nhận chủ đề, bảng màu, ngôn ngữ và chiều trong địa chỉ để đặt trong `<head>` trước lần vẽ đầu tiên (`desktop/windows/shared/boot.js`), và hiển thị khi `ready-to-show`. Cửa sổ chính và cửa sổ Giới thiệu mới mở tương tự, với màu nền chủ đề.

### Đã thêm
- **Bố cục phải sang trái trong tiếng Hebrew.** Khi chọn tiếng Hebrew, toàn trang bố cục phải sang trái (`<html dir="rtl" lang="he">`), và đổi ngay khi chuyển ngôn ngữ, không tải lại. Tiếng Anh không đổi.
  - Stylesheet dùng thuộc tính logic (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) thay vì trái và phải, nên một stylesheet phục vụ hai chiều. `rtl.css` nhỏ xử lý phần còn lại: phản chiếu thanh bên và biểu tượng có hướng (chevron, quay lại, bảng), công tắc, mũi tên danh sách và thanh bên màn hình hẹp.
  - Mã, đường dẫn, terminal, diff, sơ đồ Mermaid, phím và tên mô hình giữ trái sang phải. Tin nhắn và dữ liệu nhập theo văn bản của chúng (`unicode-bidi: plaintext`), nên câu trả lời tiếng Anh vẫn bố cục trái sang phải.
  - `direction.js` đặt ngôn ngữ và chiều trước lần vẽ đầu tiên, nên trang không nhảy.
- **Tiếng Hebrew ở mọi nơi.** Mọi chuỗi hiển thị giao diện web và shell máy tính nay có tiếng Hebrew, gồm giải thích dài. Đó là 60 mục từ điển mới (sửa thêm 8), 102 mẫu tiếng Hebrew cho tin nhắn ghép từ nhiều phần (số lượng, tên, đường dẫn) và 32 chuỗi shell mới (cửa sổ Giới thiệu, lỗi cập nhật, tên âm thanh). Tên như Freehand, MCP, GitHub, Git, gh, `SKILL.md` và tên mô hình giữ tiếng Anh, và đường dẫn cùng tên trong câu Hebrew được cách ly để không đảo ngược. Kiểm thử mới: `tests/web_hebrew_complete.js` thất bại nếu bất kỳ chuỗi giao diện hoặc shell nào không có tiếng Hebrew.
- **Hai chủ đề: CAB Parchment và Omarchy (Tokyo Night)**, với màu ứng dụng ADADP CAB. Có trong Cài đặt → **Giao diện** → **Chủ đề** (tiếng Hebrew: קלף CAB, Omarchy (לילה בטוקיו)) và tô màu trang, danh sách thả xuống cùng tùy chọn, Cài đặt, Hướng dẫn với sơ đồ Mermaid, và Giới thiệu. Mỗi cửa sổ mở với màu nền riêng của chủ đề.
- **Giới thiệu Freehand là cửa sổ riêng**, thiết kế như Hướng dẫn thay vì hộp thông báo gốc: phiên bản, phiên bản và commit upstream, ghi chú bản dựng không chính thức, bản quyền (ADADP AI LTD) và liên kết kho, giấy phép và thông báo bên thứ ba. Theo chủ đề, mở không lóe, tiếng Hebrew và phải sang trái khi ngôn ngữ là Hebrew, đóng bằng `Esc` hoặc **Đóng**.

### Đã thay đổi
- Cài đặt → **Giao diện** → **Chủ đề** là danh sách thả xuống (Hệ thống, Sáng, Tối, CAB Parchment, Omarchy).
- CI: kiểm thử nhanh Hebrew cũng kiểm tra trang phải sang trái với mã trái sang phải, Hướng dẫn mở tối, Giới thiệu mở bằng Hebrew và đóng bằng Esc và Đóng, chụp Cài đặt, hai chủ đề mới và Giới thiệu bằng Hebrew và Anh. `tests/desktop_themes_windows.js` kiểm tra chủ đề, tùy chọn cửa sổ không lóe và không còn thuộc tính trái/phải vật lý trong stylesheet.

## [0.1.5-win.1] - 2026-12-10

### Đã thay đổi
- **Dựa trên FreeHand v0.1.5** (microsoft/FreeHand, bản trước phát hành): thu gọn ngữ cảnh cứu cánh khi tắt tóm tắt tự động, loại chuỗi điều khiển terminal khỏi nội dung giao diện terminal hiển thị, sao chép chuột trong terminal giữ nguyên văn bản, `~/.freehand` (`FREEHAND_HOME`) giữ riêng tư (0700), máy chủ MCP thường trực khởi động lại sau lỗi và báo lỗi socket như tin nhắn, sửa hoàn tác đổi tên chỉ khác hoa/thường và `index.lock` ảnh chụp lỗi thời.
- Bản vá Windows được chuyển sang nền này. Hai xung đột, đều giải quyết bằng tay:
  - `mcp.py`: địa chỉ broker loopback TCP (`tcp:127.0.0.1:<port>:<secret>`) được giữ trong `_sock_call` upstream viết lại, với kiểm tra thời gian chờ và đóng gói lỗi timeout cùng socket dưới dạng `McpError` của upstream. Khởi chạy ẩn, tra cứu `npx.cmd` và xử lý `${secret:}`/`${gh:token}` không thay đổi; máy chủ thường trực khởi động lại dùng cùng cách khởi chạy ẩn. (Bản thân proxy thường trực vẫn chỉ POSIX: cần Unix socket.)
  - `snapshots.py`: lớp tương thích khóa (`fcntl` trên POSIX, `msvcrt` trên Windows) và chạy `git` ẩn được giữ trong `_git`/`_locked` mới, nay cũng dọn `index.lock` lỗi thời khi giữ khóa.
- `~/.freehand` 0700 (#412): upstream hỏi `os.getuid()`, Windows không có, nên mọi lần khởi động sẽ thất bại. Windows bỏ qua kiểm tra (thư mục riêng tư nhờ ACL).
- Tiếng Hebrew: ghi chú thu gọn mới ("Context compacted: … → ~… tokens", và "Context nearly full, compacted as a fallback: …") có mẫu tiếng Hebrew (và tiếng Trung).

## [0.1.4-win.3] - 2026-12-09

### Đã sửa
- **ACP, phần còn lại.** Chạy kiểm thử ACP riêng của upstream trên Windows phát hiện ba lỗi thực, nay đã sửa, và bốn giả định trong kiểm thử:
  - Client dừng đọc stdout giữ tác nhân mở: ghi chặn không thể hết thời gian. Luồng hỗ trợ nay ghi và trình ghi bỏ cuộc sau `STALL_S`, như POSIX, để tác nhân kết thúc và không chờ chỗ trống.
  - Kiểm tra tiến trình của kiểm thử dùng `os.kill(pid, 0)`, trên Windows kết thúc tiến trình (hoặc thất bại với WinError 87), và `$$` của Git Bash không phải Windows pid. Nay dùng `tests/pidutil.py` và `/proc/$$/winpid`.
  - Kiểm thử so `pwd` (đường dẫn MSYS, `/c/Users/...`) với đường dẫn Windows; nay dùng `pwd -W`. Kiểm thử "prompt taken first" nhập trực tiếp `fcntl`; nay dùng lớp tương thích khóa như sản phẩm. Broker không có thư mục socket riêng trên Windows (lắng nghe 127.0.0.1 với bí mật), và kiểm tra đường dẫn marker dùng `/` ở nơi Windows có `\`.
- CI chạy `test_acp.py` và `test_acp_mcp.py` của upstream làm kiểm thử bắt buộc trên runner Windows.

## [0.1.4-win.2] - 2026-12-09

### Đã thêm
- **ACP trên Windows.** `freehand acp` chạy: luồng daemon đọc stdin (không thể thăm dò pipe Windows bằng `select()`), ghi ở chế độ chặn và đường POSIX không đổi. Broker MCP phiên (`acp_mcp.py`) dùng cổng loopback với bí mật riêng mỗi phiên thay Unix socket, vì Python Windows không có `AF_UNIX`. Thông báo "không khả dụng" của 0.1.4-win.1 đã biến mất.
  - Kiểm thử: `tests/test_windows_acp.py` khởi chạy `freehand acp` qua pipe thật không cửa sổ console, khởi tạo, phiên mới và một prompt; CI cũng chạy `scripts/smoke-acp.js` với `freehand.exe` đã cài, và `test_acp.py` cùng `test_acp_mcp.py` upstream để tham khảo.
- **Tiếng Hebrew, đầy đủ hơn.**
  - Menu ứng dụng (Tệp, Chỉnh sửa, Xem, Cửa sổ, Trợ giúp, với Hướng dẫn Freehand, Kiểm tra cập nhật… và Giới thiệu Freehand), menu khay, hộp thoại cập nhật và khôi phục và cửa sổ Giới thiệu theo ngôn ngữ trang và được dựng lại khi thay đổi (`desktop/windows/language.js`; trang báo ngôn ngữ bằng `freehandDesktop.setLanguage`).
  - Thêm 138 chuỗi giao diện chưa có mục Hebrew (tin nhắn, hộp thoại Git và dự án, gợi ý cài đặt), và từ ngữ riêng của shell máy tính.
  - **Hướng dẫn tiếng Hebrew:** `docs/FREEHAND-MANUAL.he.md`. Trình xem mở khi ngôn ngữ là Hebrew (tiếng Anh nếu khác hoặc thiếu tệp) và bố cục phải sang trái chỉ trong cửa sổ riêng, mã và sơ đồ trái sang phải.
  - Cửa sổ Giới thiệu được dịch; đây là hộp thoại gốc nên không bố cục phải sang trái.
- Hướng dẫn (tiếng Anh và Hebrew) và nhật ký thay đổi này mô tả ACP và bổ sung Hebrew.

## [0.1.4-win.1] - 2026-12-09

### Đã thay đổi
- **Dựa trên FreeHand v0.1.4** (microsoft/FreeHand). Thay đổi upstream: giao diện trình duyệt không còn giữ token trong cookie (#289), phiên ACP (#228), worker MCP khởi chạy từ CLI đi kèm ứng dụng máy tính (#348), toán trong trò chuyện tốt hơn, chuyển giữa ảnh xem trước, hoàn tác và tua lại giữ chỉnh sửa riêng và sửa lỗi mô hình.
- Bản vá Windows chuyển sang v0.1.4: bộ khởi chạy MCP stdio vẫn phân giải `npx` và khởi chạy ẩn, `${secret:...}` và `${gh:token}` vẫn hoạt động trong đối số, và worker MCP phiên (`acp_mcp.py`) chạy ẩn trong nhóm tiến trình riêng và được dừng bằng `taskkill /T`.
- `freehand acp` không chạy trên Windows trong bản phát hành này (chờ trên pipe stdin với `select()`); thông báo rồi thoát. Đã sửa ở 0.1.4-win.2.
- Đọc hợp nhất và blob của hoàn tác/tua lại mới khởi chạy `git` không có cửa sổ console; kiểm thử console ẩn bắt cả hai.
- Chuỗi tiếng Hebrew cho nút xem trước ảnh mới. Hướng dẫn nay mô tả v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Đã thêm
- **Trợ giúp → Hướng dẫn Freehand** (`F1`) và **Cài đặt → Hướng dẫn Freehand** (sau Giới thiệu): hướng dẫn, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), trong cửa sổ riêng.
  - Hoạt động ngoại tuyến: marked, DOMPurify và Mermaid đi kèm (`vendor/manual/`, bản dựng kiểm tra đối chiếu `SHA256SUMS`, gồm giấy phép). Không tải gì từ mạng.
  - Làm sạch HTML, mở liên kết web bằng trình duyệt mặc định, cuộn đến liên kết `#` và danh sách mục lục, vẽ bảng, mã và sơ đồ Mermaid, theo chủ đề sáng hoặc tối ứng dụng.
  - Quy trình Markdown theo trình xem của `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Tiếng Hebrew (עברית)** trong Cài đặt → Giao diện → Ngôn ngữ, qua bảng dùng văn bản tiếng Anh làm khóa (`i18n-he.js`), như bảng tiếng Trung. Chưa có bố cục phải sang trái, thanh menu máy tính giữ tiếng Anh.
- Kiểm thử: `tests/desktop_manual_windows.js` (mục menu, mục Cài đặt, liên kết, trình xem ngoại tuyến, và hướng dẫn được vẽ trong Electron cùng tất cả sơ đồ) và `tests/web_hebrew.js` (độ bao phủ bảng, tên giữ tiếng Anh, chuyển đổi ngôn ngữ). CI: kiểm thử nhanh trình cài đặt mở hướng dẫn qua Cài đặt.

## [0.1.3-win.3] - 2026-12-09

### Đã sửa
- **Cài đặt → Kỹ năng → Nhập… tải .zip dưới dạng văn bản.**
  - Nguyên nhân: Nhập… đọc tệp bất kỳ được chọn bằng `file.text()` và đặt vào trình chỉnh sửa "Viết kỹ năng". Tên lấy từ tên tệp chỉ bỏ `.md`, nên .zip hiện dữ liệu rác `PK…` tên `android-kotlin-skill.zip`.
  - .zip, phát hiện qua tên hoặc phần đầu `PK`, nay chuyển đến trình cài đặt kỹ năng, hiển thị xem trước trước khi cài đặt gì.
  - Tệp khác không phải văn bản UTF-8 bị từ chối kèm thông báo.
  - Tên lấy từ front matter của SKILL.md; nếu không là slug của tên tệp không có phần mở rộng.
  - Bộ chọn chỉ cung cấp tệp Markdown.
- Văn bản trạng thái trống nay nhắc **Cài đặt…** cho .zip hoặc kho GitHub.

### Đã thêm
- **CI:** kiểm thử nhanh trình cài đặt điều khiển Cài đặt → Kỹ năng trong ứng dụng đã cài qua giao thức DevTools. Nhấp **Nhập…** và **Cài đặt… → Chọn tệp .zip…**, trả lời bộ chọn tệp bằng `tests/fixtures/android-kotlin-skill.zip`, và kiểm tra kỹ năng được cài nguyên vẹn.

## [0.1.3-win.2] - 2026-12-09

### Đã thêm
- **Thu nhỏ vào khay khi đóng**, bật mặc định (Cài đặt → Chung):
  - Đóng cửa sổ ẩn Freehand thành biểu tượng vùng thông báo, với tooltip "Freehand (Unofficial Windows)".
  - Nhấp biểu tượng để hiện cửa sổ. Menu có Hiện Freehand, Kiểm tra cập nhật… và Thoát.
  - Lần đầu cửa sổ ẩn, thông báo một lần nói Freehand vẫn chạy trong khay.
  - Các thao tác vẫn thoát: Thoát, Tệp → Thoát, Ctrl+Q, tắt Windows, và khởi động lại cùng cài đặt cập nhật.
  - Khởi động Freehand lần nữa hiện cửa sổ đã ẩn.
- **Trợ giúp → Giới thiệu Freehand:**
  - phiên bản bản dựng và phiên bản, thẻ và commit upstream
  - thông báo bản dựng không chính thức
  - liên kết kho lưu trữ
  - giấy phép và thông báo bên thứ ba
- **Cài đặt → GitHub:**
  - phát hiện gh và Git for Windows, cùng phiên bản, và cài mỗi thành phần bằng winget sau xác nhận
  - đăng nhập bằng `gh auth login --web` (hiển thị mã dùng một lần và mở trình duyệt)
  - hiển thị tài khoản, cung cấp `gh auth setup-git` và đăng xuất
  - công tắc thêm máy chủ MCP GitHub, token lấy từ `gh auth token` mỗi lần gọi và không bao giờ lưu bởi Freehand
- **Cài đặt → Máy chủ MCP → Thêm từ danh mục / kho lưu trữ:**
  - tìm MCP Registry chính thức hoặc nhận URL kho GitHub (ưu tiên mục khớp danh mục, nếu không suy đoán từ tệp)
  - thêm máy chủ npm (`npx`), PyPI (`uvx`), OCI (`docker`) và từ xa (`streamable-http`, `sse`)
  - hiện chính xác lệnh và mọi cài đặt trước khi chạy gì
  - lưu bí mật trong Windows Credential Manager
  - kiểm thử kết nối máy chủ bằng liệt kê công cụ
  - cung cấp cài đặt Node.js, uv và Docker qua winget
- **Cài đặt → Kỹ năng → Cài đặt…:**
  - cài kỹ năng từ kho GitHub, thư mục trong kho hoặc .zip
  - xem trước kỹ năng và kiểm tra front matter
  - cài toàn bộ thư mục mỗi kỹ năng
  - từ chối tệp lưu trữ có vượt đường dẫn hoặc liên kết
- **Tham chiếu cấu hình MCP:**
  - `${secret:NAME}` (Credential Manager) và `${gh:token}` được phân giải khi khởi chạy máy chủ, không bao giờ ghi vào `config.json`
  - client MCP hỗ trợ truyền tải HTTP+SSE cũ (`"transport": "sse"`)
- **CI:** kiểm thử nhanh trình cài đặt theo dõi hai lần khởi động thông thường và thất bại nếu cửa sổ console xuất hiện.

### Đã sửa
- **Cửa sổ cmd có thể lóe khi ứng dụng khởi động.**
  - Bộ khởi chạy máy chủ nay chạy hoàn toàn không console (`DETACHED_PROCESS`).
  - Máy chủ nền ẩn mọi console được cấp.
- **Bộ chọn mô hình phiên mới liệt kê cùng mô hình hai lần** ("ChatGPT" và "OpenAI").
  - Nguyên nhân: kết nối OpenAI cũ không khóa dùng đăng nhập ChatGPT dự phòng.
  - Kết nối khớp dịch vụ, thông tin xác thực và mô hình của kết nối mặc định không còn hiện thành nhóm.
- **Danh sách thả xuống trong Cài đặt không đọc được ở chủ đề tối** (chữ sáng trên danh sách trắng của Windows). Tùy chọn nay nhận màu chủ đề.
- **Xóa kỹ năng** nay xóa toàn bộ thư mục (sau xác nhận), không chỉ `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Đã thêm
- Bản dựng Windows x64 gốc đầu tiên của FreeHand v0.1.3: CLI, máy chủ nền và ứng dụng máy tính, không cần WSL, cập nhật từ bản phát hành của kho này.
