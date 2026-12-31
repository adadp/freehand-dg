# Freehand DG: tổng quan và hướng dẫn

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Hướng dẫn này có bốn phần: Freehand DG là gì, phiên bản Windows bổ sung gì, một số quy trình làm việc khuyến nghị và ghi chú ngắn về khắc phục sự cố. Hướng dẫn mô tả FreeHand upstream v0.2.2 và Freehand DG 0.2.2-win.4. Để đổi ngôn ngữ hướng dẫn, vào **Cài đặt → Giao diện → Ngôn ngữ**, chọn một trong 20 ngôn ngữ (tiếng Anh, Hebrew, Trung giản thể, Trung phồn thể, Pháp, Đức, Ý, Nhật, Nga, Tây Ban Nha, Hàn, Bồ Đào Nha Brazil, Ba Lan, Hà Lan, Indonesia, Thổ Nhĩ Kỳ, Ukraina, Việt, Ả Rập và Hindi) rồi mở lại **Trợ giúp → Hướng dẫn Freehand DG** (F1).


> Hoàn tác và tua lại có khôi phục tệp bảo vệ các tệp bị bỏ qua đã tồn tại khi quy tắc bỏ qua của Git hoặc nhánh thay đổi. Đầu ra Thay đổi mặc định không tiết lộ nội dung của chúng. Điểm kiểm tra lịch sử thiếu bằng chứng giữ nguyên tệp chưa rõ hoặc từ chối khôi phục; thiếu bản ghi kết thúc lượt sẽ từ chối khôi phục. Sao lưu tệp và kiểm tra thay đổi đề xuất trước khi khôi phục. Từ chối khôi phục tệp trước khi thay đổi tệp hoặc lịch sử cuộc trò chuyện nếu điểm kiểm tra hoặc nội dung đã lưu cần thiết không khả dụng. Điểm kiểm tra có thể phụ thuộc vào đối tượng Git trong dự án có thể biến mất khi dọn kho; chúng không phải bản sao lưu. Thời gian chờ điểm kiểm tra Windows giới hạn ở 10 giây. Ảnh chụp trạng thái mới bỏ qua tệp tải xuống dở phổ biến và tệp riêng lẻ trên 10 MiB. Tổng ngân sách nội dung thay đổi là 100 MiB mỗi lượt; thiếu dung lượng đĩa hoặc vượt ngân sách lượt có thể khiến lượt không có điểm kiểm tra khôi phục được. Mỗi phiên giữ tối đa 100 điểm kiểm tra, và lịch sử tệp hết hạn sau 30 ngày không có điểm kiểm tra mới hoặc bản ghi kết thúc lượt. Commit tin nhắn còn tồn tại không chứng minh điểm kiểm tra hết hạn hoặc bị loại bỏ vẫn bao phủ khôi phục tệp. Lịch sử hoàn tác không phải bản sao lưu. Điểm kiểm tra hoàn tất được sử dụng hợp lệ trong lần khôi phục thành công không còn ngăn lần Hoàn tác lành mạnh tiếp theo. Nếu không thể hoàn tất lịch sử khôi phục, từ chối khôi phục tệp thêm; tệp hoặc lịch sử cuộc trò chuyện có thể đã đổi. Kiểm tra không gian làm việc và lịch sử trước khi hoàn tác thêm; không lặp lại khôi phục. Push thường nhắm tên nhánh hiện tại trên remote đã chọn, kể cả khi nhánh theo dõi nhánh tên khác. Cài đặt upstream hoặc theo dõi tường minh được tôn trọng. Xác nhận push và pull request hiển thị chính xác đích push, còn Pull hiển thị nhánh theo dõi.

## Mục lục

1. [Freehand DG là gì](#1-freehand-dg-là-gì)
2. [Freehand DG cho Windows](#2-freehand-dg-cho-windows-adadpfreehand-dg)
3. [Quy trình làm việc khuyến nghị](#3-quy-trình-làm-việc-khuyến-nghị)
4. [Khắc phục sự cố](#4-khắc-phục-sự-cố)

---

## 1. Freehand DG là gì

Logo có hoạt ảnh khi cửa sổ mở và bạn bắt đầu cuộc trò chuyện mới. Nếu Windows yêu cầu giảm chuyển động, logo tĩnh sẽ hiển thị thay thế. Để kiểm tra tùy chọn, mở Cài đặt Windows → Trợ năng → Hiệu ứng hình ảnh → Hiệu ứng hoạt ảnh.

Freehand DG là bản dựng Windows cộng đồng của ADADP từ FreeHand, môi trường tác nhân của Microsoft Research. Nó cung cấp cho mô hình tiên tiến mô tả ngắn môi trường (khoảng 200 từ), một công cụ (`bash`) và quyền kiểm soát ngữ cảnh riêng. Bạn yêu cầu điều gì đó, và mô hình quyết định cách thực hiện: đọc tệp nào, chạy lệnh nào và lưu gì trong bộ nhớ.

Bạn có thể dùng ứng dụng máy tính, trình duyệt và CLI đi kèm DG theo ba cách. Chúng dùng chung phiên và cài đặt khi khởi chạy với cùng thư mục dữ liệu DG. Dùng `freehand.exe` đi kèm DG nếu Microsoft FreeHand cũng có trong PATH:

- **Ứng dụng máy tính:** cửa sổ với cuộc trò chuyện cạnh các bảng **Tệp**, **Thay đổi**, **Git** và **Xem trước**, cùng ngăn terminal.
- **Giao diện trình duyệt:** chạy `freehand web` để mở cùng giao diện trong trình duyệt tại `127.0.0.1`.
- **Giao diện terminal:** chạy `freehand` trong thư mục dự án. `freehand -p "task"` chạy một tác vụ không tương tác.

### Cách cuộc trò chuyện hoạt động

```mermaid
flowchart TD
    U["Bạn: yêu cầu trong cuộc trò chuyện"] --> C["Freehand DG thêm ngữ cảnh: thư mục, HĐH,<br/>AGENTS.md, danh sách kỹ năng, tên máy chủ MCP"]
    C --> M["Mô hình"]
    M -- "chạy lệnh bash" --> B["Shell: tệp, git, kiểm thử, bản dựng"]
    B -- "freehand mcp call" --> X["Máy chủ MCP"]
    B -- "đọc SKILL.md" --> S["Kỹ năng"]
    X --> B
    S --> B
    B -- "đầu ra" --> M
    M -- "trả lời" --> R["Kết quả: câu trả lời, tệp đã đổi, diff"]
    R --> U
```

- **Thư mục và dự án.** Thanh bên liệt kê **Dự án**, thư mục bạn từng làm việc, mỗi thư mục có các phiên. **Cuộc trò chuyện** chứa phiên không có dự án, làm việc trong thư mục Freehand DG tạo dưới `~/.freehand-dg/workspaces/`. Lần đầu làm việc trong thư mục, Freehand DG hỏi *"Bạn có tin cậy các tệp trong thư mục này không?"*. Câu trả lời chỉ quyết định có cung cấp `AGENTS.md` và kỹ năng dự án của thư mục cho mô hình không.
- **Mô hình và dịch vụ.** Bạn có thể đăng nhập bằng gói ChatGPT hoặc dùng khóa API. Dịch vụ gồm OpenAI, Anthropic, GitHub Copilot (thử nghiệm), Amazon Bedrock, Azure, Google Vertex AI, điểm cuối và gateway tương thích OpenAI. `/model` hoặc chip mô hình cạnh nút gửi để chuyển mô hình. Cài đặt → **Mô hình** quản lý kết nối đã lưu.
- **Công cụ.** Mô hình có một công cụ, `bash`, tự tạo những gì cần từ công cụ đó. Truy cập máy chủ MCP bằng `freehand mcp tools` và `freehand mcp call`.
- **Kỹ năng.** Kỹ năng là thư mục có `SKILL.md`. Mô hình thấy tên, mô tả và đường dẫn mỗi kỹ năng, và đọc tệp khi tác vụ phù hợp. Nhập `/NAME` yêu cầu mô hình dùng kỹ năng đó.
- **AGENTS.md.** `~/.freehand-dg/AGENTS.md` của riêng bạn và các tệp `AGENTS.md` của thư mục tin cậy được thêm vào tin nhắn đầu tiên.
- **Không có yêu cầu phê duyệt.** Freehand DG không có sandbox và không có gì hỏi bạn trước khi lệnh chạy. Lệnh chạy với quyền tài khoản của bạn. Giữ ranh giới quanh Freehand DG, ví dụ container hoặc VM cho mã bạn không tin cậy. Hook `pre_bash` trong `config.json` có thể từ chối lệnh và hoàn tác có thể khôi phục tệp.

### Khả năng chính

- Câu trả lời dạng luồng, ngắt bằng **Esc** và gửi tin nhắn khi mô hình làm việc. Tin nhắn đó đi vào bước tiếp theo, hoặc điều chỉnh câu trả lời đang viết với mô hình GPT-6 tại OpenAI.
- Hoàn tác và tua lại. Trước mỗi tin nhắn của bạn, chụp trạng thái tệp, và **Hoàn tác những thay đổi này** hoặc `/undo` khôi phục chúng. Khôi phục cần điểm kiểm tra hợp lệ, khả dụng và nội dung đã lưu.
- Diff thay đổi kể từ tin nhắn cuối cùng, với **Bình luận / phản hồi** trên tệp. Bình luận đi vào bản nháp, không gửi thẳng tới mô hình.
- Git trong ứng dụng: trạng thái, diff, stage, commit, nhánh, fetch, pull, push và pull request qua `gh`.
- Worktree, terminal tích hợp và xem trước tệp cùng trang web cục bộ.
- Phiên: tìm kiếm, đổi tên, ghim, lưu trữ, xuất dưới dạng trang web và thùng rác có thể khôi phục.
- Mới trong v0.1.4: toán trong câu trả lời hiển thị tốt hơn, có thể chuyển và vuốt giữa ảnh trong xem trước, hoàn tác và tua lại giữ chỉnh sửa của bạn. Phiên ACP (`freehand acp`) cho trình chỉnh sửa và công cụ khác điều khiển Freehand DG với máy chủ MCP riêng mỗi phiên. Chúng cũng hoạt động trong bản Windows từ win.2. Giao diện trình duyệt không còn lưu token đăng nhập trong cookie: trang xóa khỏi địa chỉ và gửi trong tiêu đề (upstream #289).

### Giữ cuộc trò chuyện trước khi gửi tin nhắn

Nhấp tiêu đề cuộc trò chuyện mới, nhấn **F2**, hoặc dùng `/rename` để đặt tên trước khi gửi gì. Việc này lưu cục bộ mà không gửi tin nhắn. Nếu worktree Git mới đang chờ, xóa lựa chọn đó trước khi đặt tên mà không gửi.

Đặt tiêu đề hoặc ghim cuộc trò chuyện. Nó sẽ hiện trong phần thường dùng trên thanh bên và bạn có thể tìm trong **Tìm kiếm** hoặc **Đi đến bất kỳ đâu**. Cuộc trò chuyện trống chưa chạm vào không vào lịch sử. Cuộc trò chuyện đã lưu trữ vẫn hiện trong tìm kiếm. Cuộc trò chuyện **Không có dự án** giữ thư mục làm việc ban đầu khi bạn sao chép hoặc chuyển nội dung vào dự án; để mở thư mục đó, dùng **Tệp → Thao tác thư mục → Mở thư mục làm việc**.

### Các phần cài đặt

| Phần | Mục đích |
|---|---|
| Chung | Cách cuộc trò chuyện hoạt động, trình chỉnh sửa mở tệp, thông báo, và trong bản Windows, thu nhỏ vào khay khi đóng, **Khởi động** (tối đa hóa hoặc toàn màn hình) và **Cập nhật** (kiểm tra và tải tự động) |
| Giao diện | Chủ đề (Hệ thống, Sáng, Tối, và trong bản Windows CAB Parchment và Omarchy), kiểu chữ, mật độ, ngôn ngữ (20 ngôn ngữ) |
| Phím tắt | Đổi phím cho thao tác phổ biến |
| Mô hình | Mô hình và kết nối mặc định, và đăng nhập |
| Ngữ cảnh | Tóm tắt tự động tùy chọn cho cuộc trò chuyện dài (mặc định tắt) |
| Máy chủ MCP | Thêm, kiểm tra và xóa máy chủ MCP |
| Kỹ năng | Kỹ năng của bạn: cài, nhập, viết, chỉnh sửa, xóa |
| GitHub | Bản Windows: gh, Git for Windows, đăng nhập GitHub, máy chủ MCP GitHub |
| Mức sử dụng | Chi phí ước tính từ mức dùng token |
| Không gian làm việc | Thư mục Freehand DG tạo cho cuộc trò chuyện không có dự án |
| Thùng rác | Cuộc trò chuyện đã xóa |
| Giới thiệu | Phiên bản và tình trạng dịch vụ, và (bản Windows) **Có gì mới** |
| Hướng dẫn Freehand DG | Bản Windows: mở hướng dẫn này trong cửa sổ riêng |

### Phím và lệnh gạch chéo

| Phím (ứng dụng máy tính / trình duyệt) | Thao tác |
|---|---|
| `Ctrl+N` | Phiên mới |
| `Ctrl+O` (ứng dụng máy tính) | Mở thư mục |
| `Ctrl+K` | Đi đến bất kỳ đâu / tìm kiếm phiên |
| `Ctrl+B` | Hiện hoặc ẩn thanh bên |
| `Ctrl+,` | Cài đặt |
| `Ctrl+F`, `Ctrl+G` | Tìm trong cuộc trò chuyện, kết quả tiếp theo |
| `Alt+1` … `Alt+3` (ứng dụng máy tính) | Bảng Tệp, Git, Terminal |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Gửi / xuống dòng / xếp hàng tin tiếp theo |
| `Esc` | Dừng mô hình |

| Lệnh gạch chéo | Thao tác |
|---|---|
| `/new`, `/resume`, `/rename` | Bắt đầu, tiếp tục hoặc đặt tên phiên |
| `/model`, `/effort` | Đổi mô hình hoặc mức suy luận |
| `/diff`, `/undo` | Xem thay đổi, khôi phục tệp |
| `/mcp`, `/skills` | Mở cài đặt Máy chủ MCP hoặc Kỹ năng |
| `/login`, `/settings`, `/help` | Đăng nhập, mở cài đặt, liệt kê lệnh |
| `/NAME` | Yêu cầu mô hình dùng kỹ năng tên NAME |

Giao diện terminal có thêm phím và lệnh, như `/init`, `/review` và `/export`. Được liệt kê bằng `?` và `/help`.

---


## 2. Freehand DG cho Windows (adadp/freehand-dg)

> Freehand DG là phiên bản Windows của dự án FreeHand Microsoft, do ADADP AI LTD duy trì độc lập. ADADP không liên kết với Microsoft. Microsoft không tài trợ hay chứng thực phiên bản này.

Microsoft FreeHand hỗ trợ macOS và Linux. [Bản xem trước v0.2.0](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) cũng cung cấp trình cài đặt ứng dụng Windows x64 gốc chính thức, CLI và giao diện trình duyệt. Xem [hướng dẫn Windows](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). Dựng từ mã nguồn là tùy chọn.

Freehand DG 0.2.2-win.4 là phiên bản Windows độc lập dựa trên upstream v0.2.2. Cả hai phiên bản gốc dùng Git for Windows không có WSL. DG bổ sung Delivery Guard tùy chọn, bằng chứng bàn giao có thể xác minh và bản ghi phê duyệt của con người, giao diện 20 ngôn ngữ với hỗ trợ phải sang trái cho tiếng Hebrew và tiếng Ả Rập, chủ đề bổ sung, hướng dẫn bản địa hóa và các cải tiến ứng dụng máy tính Windows cùng bộ cập nhật riêng. Báo lỗi DG tại [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues); báo lỗi Microsoft FreeHand cho dự án upstream.

**Quan trọng khi nâng cấp:** Freehand DG 0.2.2-win.4 dùng `%USERPROFILE%\.freehand-dg`, riêng với `%USERPROFILE%\.freehand` của Microsoft FreeHand. Nâng cấp từ bản DG cũ bắt đầu hồ sơ dữ liệu mới trừ khi thư mục chính mới đã tồn tại. Cuộc trò chuyện, bản nháp, kỹ năng, cài đặt và dữ liệu đăng nhập cũ không bị chuyển hay xóa. Chỉ ngôn ngữ và chủ đề máy tính đã lưu của bạn được chuyển vào thư mục chính DG mặc định còn thiếu; cài đặt thư mục chính mới hiện có và hồ sơ ghi đè tường minh không bị ghi đè. Danh sách cuộc trò chuyện trống không nghĩa là dữ liệu bị mất. Giữ thư mục cũ và bản sao lưu. `FREEHAND_HOME` tường minh ghi đè mặc định; không trỏ hai phiên bản vào cùng thư mục dữ liệu. Danh mục `~/.agents/skills` dùng chung, Windows Credential Manager và thông tin xác thực Git/GitHub bên ngoài không được cách ly bởi thư mục này; hồ sơ không mặc định tường minh không phát hiện kỹ năng dùng chung.

**Trước khi nâng cấp từ 0.1.6-win.4:** Khi dùng cài đặt DG gốc và hồ sơ dữ liệu gốc, xuất cuộc trò chuyện muốn đọc sau dưới dạng HTML (gồm tóm tắt biên nhận máy chủ). Với bằng chứng Delivery Guard đã niêm phong, dùng Bằng chứng → Xuất riêng để lưu báo cáo Markdown. Đây là bản tham khảo, không phải hồ sơ có thể nhập hoặc nhật ký biên nhận đầy đủ. Kiểm tra trước khi chia sẻ. Thoát cả hai phiên bản và giữ bản sao lưu riêng thư mục dữ liệu cũ và tùy chọn máy tính DG. Không sao `auth.json`, thông tin xác thực hoặc toàn bộ thư mục cũ vào hồ sơ mới, hoặc trỏ hai phiên bản vào cùng thư mục chính. Để quay lại, thoát DG và khôi phục trình cài đặt cũ đã xác minh vào vị trí gốc; giữ cả hai thư mục dữ liệu và chỉ dùng thư mục chính cũ sau khi xác nhận Microsoft FreeHand không dùng nó. Nếu cần truy cập dữ liệu cũ sau nâng cấp, giữ nguyên bản gốc và xác minh khôi phục trên bản sao riêng trước. Xem [kiểm tra cùng tồn tại và khôi phục](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md) để biết tình huống đã kiểm thử.

### Cài đặt

1. **Cần Git for Windows.** Cài từ lựa chọn Setup tùy chọn hoặc làm theo [Thiết lập Git for Windows](#thiết-lập-git-for-windows-bắt-buộc) bên dưới.
2. **Tải** `Freehand-DG-Windows-<version>-x64-Setup.exe` (bản trước 0.1.6-win.4 dùng `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) và `SHA256SUMS.txt` từ [bản phát hành mới nhất](https://github.com/adadp/freehand-dg/releases/latest).
3. **Kiểm tra tải xuống:** chạy `Get-FileHash .\Freehand-*-Windows-*.exe` trong PowerShell và so mã băm với dòng cho tệp đó trong `SHA256SUMS.txt`.
4. **Chạy trình cài đặt sau xác minh.** Ngay cả trình cài đặt ký số cũng có thể kích hoạt SmartScreen. Xác minh trạng thái ký, nhà phát hành và checksum dự kiến trên GitHub release; dừng nếu không khớp. Setup cung cấp cài đặt theo người dùng và cho chọn thư mục. Trong 0.2.2-win.4, cài mới mặc định vào `%LOCALAPPDATA%\Programs\freehand-dg`. Nâng cấp giữ thư mục DG riêng hợp lệ. Không bao giờ chọn thư mục `freehand-desktop` của Microsoft. Nếu Setup báo cài đặt trộn lẫn hoặc đăng ký cũ chưa xử lý, dừng và lấy hướng dẫn khôi phục; không xóa hồ sơ nào. Hoàn tất công việc và thoát Freehand DG; dịch vụ nền có thể vẫn hoạt động đến khi rảnh. Setup và trình gỡ cài đặt từ chối khi tệp thực thi hoặc backend DG còn chạy, thay vì ép dừng.
5. **Khởi động Freehand DG** từ menu Start sau khi Git for Windows sẵn sàng, rồi đăng nhập. (Cài đặt nâng cấp có thể giữ lối tắt được quản lý hiện có nếu tên mới đã bị chiếm.)

### Thiết lập Git for Windows (bắt buộc)

Freehand DG dùng cả **Git** và **Git Bash** cho kho lưu trữ, theo dõi thay đổi tệp và lệnh shell. Cần Git for Windows để Freehand DG hoạt động đúng. Tùy chọn cài Git không đánh dấu sẵn ở trang Setup cuối hiện khi cài mới mà thiếu Git. Nếu hiện, hoàn tất Freehand DG Setup, hoàn tất trình cài Git riêng, rồi khởi động Freehand DG từ Start. Dùng mục `Git.Git` của WinGet với nguồn `winget` chính thức, lựa chọn tương tác và không tự nâng cấp. WinGet là danh mục do Microsoft duy trì, không phải dự án Git for Windows. Nếu thiếu WinGet, dùng [tải Git for Windows chính thức](https://git-scm.com/download/win). Hủy, ngoại tuyến và bỏ qua không hoàn tác cài Freehand DG. Cài Git trước khi dùng Freehand DG. Nếu Git cấu hình một phần, theo hướng dẫn dưới thay vì cài lại mù quáng.

Khi Git Setup hiện nhiều lựa chọn, dùng khuyến nghị này. Tùy chọn có thể hơi khác theo phiên bản trình cài; xem [tham khảo cài đặt GUI chính thức](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Trang Setup | Lựa chọn khuyến nghị | Lý do |
|---|---|---|
| Đích / thành phần | Giữ vị trí Git for Windows thông thường và thành phần mặc định, gồm Git Bash. Lối tắt, Git GUI, liên kết tệp và Git LFS tùy cá nhân. | Phát hiện chuẩn hoạt động; WSL bash không thay thế được. |
| Trình chỉnh sửa mặc định | Nano, hoặc Visual Studio Code / trình chỉnh sửa ưa thích nếu đã cài. | Chọn trình chỉnh sửa bạn dùng được cho thông điệp commit; không bắt buộc Vim. |
| Tên nhánh ban đầu | Ghi đè bằng `main`. | Chỉ ảnh hưởng kho mới; nhánh hiện có không đổi. |
| PATH | **Git from the command line and also from 3rd-party software** (tùy chọn giữa, cần để Freehand DG hoạt động đáng tin cậy). | Freehand DG cần `git.exe` trên PATH; tránh thay lệnh hệ thống Windows toàn cục bằng công cụ Unix. |
| Tệp thực thi SSH | OpenSSH đi kèm. | Hoạt động không cần thiết lập SSH riêng. Cấu hình SSH được quản lý hiện có có thể dùng OpenSSH ngoài. |
| Truyền tải HTTPS | Thư viện Windows Secure Channel gốc (Schannel); OpenSSL cũng được hỗ trợ. | Dùng tin cậy chứng chỉ Windows, đặc biệt hữu ích trên PC được quản lý. Không bao giờ tắt xác minh TLS. |
| Kết thúc dòng | Checkout nguyên trạng, commit kết thúc dòng kiểu Unix (khuyến nghị cho mã đa nền tảng). | Tránh chuyển đổi ngoài ý muốn; luôn tôn trọng `.gitattributes` và chính sách dự án. |
| Terminal Git Bash | MinTTY (mặc định), hoặc console Windows nếu muốn. | Ảnh hưởng cửa sổ Git Bash tương tác, không ảnh hưởng terminal nội bộ Freehand DG. |
| Hành vi mặc định `git pull` | Chỉ fast-forward (khuyến nghị). | Nếu nhánh phân kỳ Git dừng và hỏi bạn quyết định; không âm thầm merge hoặc rebase. |
| Trình hỗ trợ xác thực | Git Credential Manager. | Đăng nhập an toàn qua trình duyệt khi cần. GitHub CLI riêng và tùy chọn; không bao giờ dán bí mật vào trò chuyện. |
| Tùy chọn bổ sung / thử nghiệm | Bật cache hệ thống tệp; để symlink tắt trừ khi dự án yêu cầu rõ và máy chủ hỗ trợ. Giữ mặc định tùy chọn thử nghiệm. | Tránh thay đổi Windows và yêu cầu quyền bổ sung. |

Đóng và mở lại terminal sau Git Setup. Trong **PowerShell mới**, kiểm tra:

```powershell
git --version
where.exe git
```

Sau đó mở **Git Bash** từ Start và chạy:

```bash
bash --version
git --version
```

Cả hai phải trả phiên bản. Nếu PowerShell không tìm thấy Git, mở lại trình cài Git và chọn tùy chọn PATH giữa hoặc hỏi quản trị viên. Nếu không có Git Bash, cài bản Git for Windows thông thường. Khởi động lại Freehand DG và kiểm tra **Cài đặt → GitHub → Công cụ**. Tuân chính sách cài đặt và bảo mật đã phê duyệt của tổ chức. Cài đặt Git, kho, thông tin xác thực và bản cài Git hiện có không bị Freehand DG Setup hoặc trình gỡ cài đặt thay đổi hay xóa.

### Cách bạn nhận cập nhật

Kiểm tra tự động phát hành Microsoft mới (`watch-upstream`) hiện bị tắt. Khi ADADP công bố bản DG trên GitHub, ứng dụng máy tính có thể kiểm tra và tải theo cài đặt của bạn.

```mermaid
flowchart TD
    RL["ADADP công bố bản Freehand DG trên GitHub"]
    RL --> A["Ứng dụng kiểm tra âm thầm 15 giây sau khởi động<br/>và mỗi giờ (nếu công tắc bật),<br/>hoặc trong Trợ giúp → Kiểm tra cập nhật…"]
    A --> Q{"Bản phát hành<br/>mới hơn?"}
    Q -- "không" --> Z["Không hiện gì<br/>(cửa sổ cập nhật báo đã cập nhật)"]
    Q -- "có" --> D{"Bật tải xuống<br/>trong nền?"}
    D -- "không" --> AV["Thông báo: Có bản cập nhật.<br/>Tải xuống"]
    AV --> V
    D -- "có" --> V["Tải âm thầm, kiểm tra SHA-512<br/>từ latest.yml"]
    V --> RS["Thông báo: Bản cập nhật đã sẵn sàng.<br/>Khởi động lại để cập nhật"]
    RS --> IN["Cài khi khởi động lại hoặc thoát,<br/>khi dịch vụ nền có thể dừng"]
    IN --> WN["Lần khởi động đầu phiên bản mới:<br/>Có gì mới mở một lần"]
```

Ứng dụng chỉ đọc bản phát hành từ adadp/freehand-dg, không bao giờ từ luồng Microsoft. Từ 0.1.5-win.3 cập nhật như các ứng dụng máy tính khác: kiểm tra và tải âm thầm, hiện thông báo nhỏ trên chân thanh bên khi sẵn sàng; **Khởi động lại để cập nhật** cài đặt, và cũng có thể cài khi thoát Freehand DG. Cài đặt → **Chung** → **Cập nhật** có hai công tắc (**Tự động kiểm tra cập nhật**, **Tự động tải cập nhật trong nền**), cả hai bật mặc định. Trợ giúp → **Kiểm tra cập nhật…** mở cửa sổ cập nhật, hiện kiểm tra, phiên bản mới và ghi chú, tiến độ tải và **Khởi động lại để cập nhật**.

Khi tắt tải tự động, thông báo **Có bản cập nhật** và cung cấp **Tải xuống**. Trong cửa sổ cập nhật, **Để sau** giữ bản đã tải cho lần khởi động hoặc thoát tiếp theo. Sau cập nhật, cửa sổ **Có gì mới** tự mở một lần: giống **Trợ giúp → Có gì mới**, liệt kê mọi bản phát hành bên trái và chọn bản mới nhất (xem bảng dưới).

### Đóng Freehand DG và nâng cấp an toàn

- **Thu nhỏ** (`–`) giữ Freehand DG trong thanh tác vụ. **Đóng** (`X`) mặc định ẩn cửa sổ vào khay hệ thống.
  Nhấp biểu tượng khay để mở lại. Nếu tắt **Thu nhỏ vào khay khi đóng** trong Cài đặt → **Chung**,
  đóng cửa sổ cuối sẽ thoát ứng dụng máy tính.
- **Tệp → Thoát hoàn toàn Freehand** (Ctrl+Q) hoặc thoát hoàn toàn trong menu khay lưu bản nháp và dừng dịch vụ cục bộ rảnh. Nếu công việc hoặc terminal tích hợp đang chạy, hoàn tất trước. Đóng cửa sổ thông thường vẫn giữ dịch vụ chạy.
- Mặc định, dịch vụ dừng sau **10 phút không hoạt động**. Đếm ngược không chạy khi
  tác vụ cuộc trò chuyện hoặc terminal đang chạy, hoặc khi trang Freehand DG vẫn lắng nghe cập nhật, kể cả trong tab trình duyệt khác.
  Đóng cửa sổ máy tính không bắt đầu đếm ngược cố định 10 phút.
- Trước khi nâng cấp, hoàn tất tác vụ đang hoạt động, lưu bản nháp và công việc terminal, dừng terminal đang chạy khi làm xong,
  và đóng trang Freehand DG khác. Cập nhật trong ứng dụng, chọn **Khởi động lại để cập nhật**. Bản tải cũng có thể
  cài khi thoát. Freehand DG hoãn cài nếu dịch vụ bận hoặc không thể dừng an toàn.
- Với nâng cấp độc lập, dùng **Tệp → Thoát hoàn toàn Freehand** hoặc **Thoát hoàn toàn Freehand** ở khay trước khi chạy trình cài. Nếu báo
  Freehand DG vẫn đang chạy, hoãn nâng cấp, kiểm tra cửa sổ hoặc trang còn mở và công việc đang chạy, và cho
  dịch vụ nền thời gian tự dừng. Không ép đóng tiến trình để vượt qua thông báo.
- **Nâng cấp lên phiên bản dựa trên 0.2.0:** đọc thông báo thư mục chính riêng đầu phần này trước khi nâng cấp. Hồ sơ dữ liệu cũ không tự chuyển.
- **Bản cài đặt cũ.** Trình cài được đổi tên ở 0.1.6-win.4. Nếu dùng 0.1.6-win.2 trở về trước, sao lưu hồ sơ cũ trước, rồi tải, xác minh và chạy trình cài DG mới nhất thủ công.

### Đặc điểm của bản chuyển cổng gốc

- **Git Bash.** Lệnh mô hình, `!commands` và hook chạy trong `bash.exe` của Git for Windows. Không bao giờ dùng `bash.exe` của WSL. Đường dẫn Windows có dạng `/c/...` trong shell đó.
- **ConPTY.** Terminal tích hợp dùng Windows ConPTY gốc upstream, không pywinpty. Tôn trọng `FREEHAND_TERMINAL_SHELL`, rồi `SHELL` được hỗ trợ, Git Bash, PowerShell và cuối cùng cmd. Terminal do người dùng điều khiển khác công cụ Git Bash của tác nhân.
- **ACP.** `freehand acp` chạy trên Windows như Linux và macOS: JSON-RPC qua stdin và stdout. Không thể thăm dò pipe Windows, nên luồng nền đọc stdin và ghi ở chế độ chặn. Python trên Windows không có Unix socket, nên broker cho lệnh `freehand mcp` của mô hình đến máy chủ MCP phiên lắng nghe cổng loopback và mỗi yêu cầu mang bí mật giữ trong thư mục riêng phiên. Các máy chủ khởi chạy ẩn trong nhóm tiến trình riêng và dừng bằng `taskkill /T`.
- **Console ẩn.** Tiến trình nền (git, bash, hook, máy chủ MCP) khởi chạy không console, nên không lóe cửa sổ. Từ win.2, bộ khởi chạy của ứng dụng máy tính hoàn toàn không console.

### Tính năng bản dựng Windows bổ sung

| Tính năng | Đường dẫn thao tác | Chức năng |
|---|---|---|
| GitHub | Cài đặt → **GitHub** | **Công cụ:** hiện gh và Git for Windows đã cài chưa, cùng phiên bản, cung cấp **Cài đặt bằng winget…** sau khi hiện lệnh và yêu cầu xác nhận.<br/>**Tài khoản:** **Đăng nhập GitHub** chạy `gh auth login --web --git-protocol https`. Mã dùng một lần hiện với **Sao chép mã**, và github.com/login/device mở. Khi đăng nhập, có **Thiết lập thông tin xác thực Git** (`gh auth setup-git`) và **Đăng xuất…**.<br/>**MCP:** công tắc **Thêm máy chủ MCP GitHub** thêm `https://api.githubcopilot.com/mcp/`. Tiêu đề là `Bearer ${gh:token}`, Freehand DG hỏi gh lấy token mỗi lần và không bao giờ lưu. |
| Trình cài MCP | Cài đặt → **Máy chủ MCP** → **Thêm từ danh mục / kho lưu trữ** | Tìm MCP Registry chính thức, hoặc nhận URL kho GitHub. Hỗ trợ npm (`npx`), PyPI (`uvx`), ảnh Docker và máy chủ từ xa (HTTP dạng luồng, SSE). Không chạy gì trước xác nhận. |
| Trình cài kỹ năng | Cài đặt → **Kỹ năng** → **Cài đặt…** | Đọc kho GitHub, thư mục `tree/<branch>/<path>` hoặc `.zip`. Liệt kê kỹ năng tìm được, kiểm tra front matter và cài nguyên vẹn mỗi kỹ năng vào thư mục kỹ năng sau khi bạn chọn **Cài đặt**. |
| Nhập… | Cài đặt → **Kỹ năng** → **Nhập…** | Cho một `SKILL.md`. Từ win.3, `.zip` chọn ở đây mở xem trước Cài đặt…. Tệp không phải văn bản khác bị từ chối kèm thông báo. Tên lấy từ front matter hoặc slug của tên tệp. |
| Thu nhỏ vào khay khi đóng | Cài đặt → **Chung** | **Bật mặc định.** Đóng cửa sổ ẩn vào biểu tượng khay. Nhấp để mở lại. Menu có **Hiện Freehand DG**, **Kiểm tra cập nhật…** và **Thoát hoàn toàn Freehand**. Lần đầu, thông báo nói Freehand DG vẫn chạy trong khay. Thoát hoàn toàn tường minh dừng dịch vụ rảnh sau khi lưu bản nháp; công việc hoặc terminal tích hợp đang chạy sẽ chặn. |
| Giới thiệu | **Trợ giúp → Giới thiệu Freehand DG** | Cửa sổ riêng với phiên bản bản dựng, phiên bản và commit upstream, thông báo không chính thức, bản quyền và liên kết kho, giấy phép, thông báo bên thứ ba. Theo chủ đề và ngôn ngữ, đóng bằng `Esc` hoặc nút đóng thanh tiêu đề. |
| Cập nhật | Tự động; **Trợ giúp → Kiểm tra cập nhật…**; Cài đặt → **Chung** → **Cập nhật** | Kiểm tra âm thầm 15 giây sau khởi động rồi mỗi giờ khi ứng dụng mở (và khi máy tính thức), tải nền, hiện **Bản cập nhật đã sẵn sàng → Khởi động lại để cập nhật** trên thanh bên; cũng có thể cài khi thoát. **Kiểm tra cập nhật…** mở cửa sổ cập nhật (đang kiểm tra, đã cập nhật, bản mới và ghi chú, tiến độ, khởi động lại hoặc lỗi). Hai công tắc, bật mặc định: kiểm tra tự động và tải tự động. |
| Tùy chọn khởi động | Cài đặt → **Chung** → **Khởi động** | Hai công tắc, cả hai **tắt mặc định**: **Khởi động Freehand DG tối đa hóa** và **Khởi động Freehand DG toàn màn hình**. Áp dụng lần khởi động tiếp; cửa sổ vẫn mở ẩn theo màu chủ đề và hiện đã tối đa hóa hoặc toàn màn hình khi trang đã vẽ. Không thể cùng áp dụng: bật một sẽ tắt cái kia (ưu tiên toàn màn hình nếu tệp cài đặt có cả hai). `F11` thoát toàn màn hình. Nhớ vị trí cửa sổ thông thường cuối cùng để bỏ tối đa hóa hoặc thoát toàn màn hình đưa về đó; bỏ vị trí trên màn hình không còn kết nối. |
| Có gì mới | Tự mở lần khởi động đầu sau cập nhật; **Trợ giúp → Có gì mới**; Cài đặt → **Giới thiệu** → **Có gì mới** | Cửa sổ như Giới thiệu và cửa sổ cập nhật (theo chủ đề, phải sang trái trong tiếng Hebrew, không lóe, đóng bằng `Esc` hoặc thanh tiêu đề). Liệt kê mọi bản bên trái, bản mới nhất đầu tiên và được chọn, và hiện hai phần cho bản bạn chọn: **thay đổi của FreeHand gốc** (hiện với bản đầu tiên dựa trên mỗi phiên bản upstream) và **thay đổi của bản Windows này** (thêm, đổi, sửa). Giao diện và hoạt động giống nhau dù tự mở sau cập nhật hoặc từ menu. Hộp đánh dấu chân trang **Hiện lại ở lần khởi động tiếp theo** tắt mỗi lần mở; đóng bằng cách nào cũng đánh dấu đã xem, chỉ hiện lại lần khởi động tiếp nếu đánh dấu hộp. Cài mới không hiện gì. |
| Hướng dẫn Freehand DG | **Trợ giúp → Hướng dẫn Freehand DG** (`F1`), hoặc Cài đặt → **Hướng dẫn Freehand DG** → **Mở hướng dẫn** | Mở hướng dẫn trong cửa sổ riêng. Hoạt động ngoại tuyến: trình xem Markdown và sơ đồ Mermaid đi kèm ứng dụng, không tải gì từ internet. Danh sách mục lục bên trái và liên kết `#` nhảy trong trang, liên kết web mở trong trình duyệt mặc định và màu theo chủ đề ứng dụng (cửa sổ mở trong chủ đề đó, không lóe trắng). |
| Tiếng Hebrew | Cài đặt → **Giao diện** → **Ngôn ngữ** → **עברית** | Dịch văn bản giao diện (thanh bên, cài đặt, bảng, nút, tooltip). Tên như Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` và `AGENTS.md` giữ tiếng Anh. Menu máy tính (Tệp, Chỉnh sửa, Xem, Cửa sổ, Trợ giúp), menu khay, hộp thoại cập nhật và khôi phục và cửa sổ **Giới thiệu Freehand DG** cũng theo ngôn ngữ, menu đổi ngay khi chuyển. Từ 0.1.5-win.2 toàn trang bố cục phải sang trái, thanh bên bên phải, đổi ngay khi chuyển. Mã, đường dẫn, terminal và sơ đồ giữ trái sang phải, mỗi tin nhắn theo văn bản riêng, nên câu trả lời tiếng Anh đọc trái sang phải. Hướng dẫn mở tiếng Hebrew (`FREEHAND-MANUAL.he.md`), phải sang trái; trở về tiếng Anh nếu thiếu tệp. Trong danh sách mô hình và chip cạnh nút gửi, biểu tượng thương hiệu mô hình giữ khoảng cách trước tên, trong cả Hebrew và Anh. |
| Chủ đề | Cài đặt → **Giao diện** → **Chủ đề** | Ngoài Hệ thống, Sáng và Tối: **CAB Parchment**, chủ đề giấy ấm, và **Omarchy (Tokyo Night)**, xanh tối, cả hai dùng màu ứng dụng ADADP CAB. Tô màu trang, Cài đặt, danh sách, hướng dẫn và sơ đồ, Giới thiệu. |

```mermaid
flowchart TD
    S["Cài đặt → Máy chủ MCP →<br/>Thêm từ danh mục / kho lưu trữ"] --> Q["Tìm MCP Registry,<br/>hoặc dán URL kho GitHub"]
    Q --> C["Chọn máy chủ"]
    C --> W["Chọn cách chạy:<br/>npx, uvx, docker hoặc từ xa"]
    W --> F["Điền cài đặt; bí mật đưa<br/>vào trường mật khẩu"]
    F --> P{"Đã cài runtime?<br/>Node.js, uv, Docker"}
    P -- "không" --> WI["Cài đặt bằng winget…<br/>(sau khi xác nhận)"]
    WI --> RV
    P -- "có" --> RV["Đánh giá và thêm…: lệnh chính xác,<br/>nguồn, nơi lưu bí mật"]
    RV -- "hủy" --> S
    RV -- "Thêm và kiểm tra" --> ST["Bí mật lưu trong Windows<br/>Credential Manager dưới Freehand/NAME"]
    ST --> CF["Máy chủ ghi vào config.json;<br/>chỉ chứa tên bí mật"]
    CF --> TT["Kiểm tra: liệt kê công cụ máy chủ"]
```

### Làm mới cache Anthropic tùy chọn

Windows mặc định tắt làm mới cache trả phí. Trong phiên Anthropic thông thường, làm mới prompt được lưu cache trong lệnh dài có thể phát sinh phí nhà cung cấp kể cả khi không hiện câu trả lời. Tổng phiên gồm phí này và ghi riêng. Delivery Guard luôn tắt những lần làm mới này.

Để bật, thêm trường `"cache_keepalive_s": 240` vào đối tượng JSON hiện có trong `config.json`. Chọn khoảng cách lớn hơn 0 và nhỏ hơn 300 giây. Đặt `0` hoặc `null` để tắt. Phiên đã lưu có thể giữ khoảng cách được cấu hình tường minh.

Ví dụ cấu hình tắt làm mới cache:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Bắt đầu tại đây.** Chọn **Dùng thử Delivery Guard** để xem các mô phỏng có hướng dẫn, được ghi nhãn rõ ràng về mã thay đổi và kỳ vọng kiểm thử thay đổi. Các ví dụ không tạo cuộc gọi mô hình, tệp hay quyết định bàn giao. Để rà soát thực tế, chọn **Rà soát các thay đổi của tôi** và chọn diff văn bản khả dụng trong Git. Kiểm tra yêu cầu, văn bản gửi đi và lộ trình trước khi chủ động gửi. Stage các thay đổi dự kiến trước khi rà soát diff đã stage.

Sau khi hoàn thành lượt rà soát, chọn **Xem bằng chứng** và tạo niêm phong cho đúng biên nhận của lượt rà soát đó. Lỗi biểu mẫu giữ nguyên lượt rà soát đã chọn và các trường đã nhập. Phê duyệt gắn với lượt rà soát, phê duyệt thủ công không có rà soát và quyết định trong quá khứ có nhãn riêng; kiểm tra thành công không phải là chấp nhận. Nếu bằng chứng liên kết thay đổi, thực hiện lượt rà soát mới và niêm phong biên nhận mới. Thời điểm kiểm tra cuối thể hiện một lần quan sát, không phải giám sát liên tục. Kiểm tra trạng thái hiện tại trước khi quyết định. Xác nhận là chấp nhận phát hiện cụ thể mà không giải quyết nó hoặc phê duyệt bàn giao. Khuyến cáo Commit tùy chọn báo cáo bằng chứng được ghi nhận lần cuối và phạm vi chưa xác minh mà không quét mới trong hộp xác nhận hoặc chặn Git.

[Xem trình diễn đánh giá](https://freehand.adadp.com/#demo) (35 giây) · [Xem ví dụ tính tiền](https://freehand.adadp.com/#evidence) (42 giây)

Trong ví dụ tính tiền, đánh giá bao phủ `return subtotal + tax`. Ai đó xóa `+ tax` trước khi bạn niêm phong bằng chứng. Delivery Guard phát hiện thay đổi và vô hiệu hóa **Ghi nhận phê duyệt**. Đánh giá diff cập nhật và niêm phong biên nhận mới trước khi quyết định. Câu trả lời mô hình được viết sẵn. Kiểm tra bằng chứng cục bộ chạy trong dự án Git kiểm thử.

**Tuyến và biên nhận.** Chỉ báo cạnh Gửi hiển thị Trò chuyện thường, Review có bảo vệ hoặc Probe, Work, Verify cục bộ.
Bản xem trước văn bản gửi đi xác định kết nối được chọn, giới hạn thời gian và giới hạn số lần thử; tiêu đề không thuộc
nội dung Review. Máy chủ kiểm tra lại khi bạn gửi. Lệnh bị chặn hoặc không hợp lệ giữ nguyên bản nháp. Biên nhận
phân biệt số lượt được phép, dành trước và đã gửi, dọn dẹp cục bộ, mức sử dụng quan sát và chấp nhận HOLD.
Mức sử dụng bị thiếu là Không xác định. Đánh giá diff đã chọn của Git mở bản xem trước tường minh; thêm yêu cầu và kiểm tra
văn bản và phía đã chọn trước khi gửi. Nếu diff đổi, làm mới và chọn lại. Sao chép giữ bản nháp có nội dung.
Bảng Thay đổi kể từ điểm kiểm tra gần nhất so với điểm kiểm tra cuộc trò chuyện, không phải trạng thái Git;
gồm chỉnh sửa thủ công. Dùng Xem thay đổi Git để xem thay đổi kho. Tên hiển thị Freehand DG không
thay đổi định danh sản phẩm hoặc hồ sơ đã cài hiện có.

Chọn khiên **Delivery Guard** cạnh **Đính kèm**. Bảng liệt kê **Probe**, **Review**, **Work** và **Verify**. Khiên mở ở Probe, kiểm tra khả năng cục bộ. Chọn `/adadp-delivery-guard` từ menu gạch chéo mở cùng bảng mà không gửi. Mở rộng **Tham số và giới hạn** cho cả hai dạng Probe. **Chèn ví dụ** điền vào trình soạn thảo trống đủ điều kiện mà không gửi gì; chỉnh sửa ví dụ rồi chọn **Gửi** tường minh. Nếu trình soạn có văn bản (kể cả khoảng trắng), tệp đính kèm hoặc đang bận, dùng **Sao chép**. Mở hoặc đóng bảng không kích hoạt Guard hoặc đổi bản nháp.

Dùng Delivery Guard để kiểm tra kế hoạch, phát hiện yêu cầu thiếu, hoặc thử và xác minh thay đổi văn bản nhỏ mà không đụng tệp. Được đóng gói sẵn và mặc định tắt. Chỉ lệnh bạn gửi trực tiếp từ hộp trò chuyện mới khởi động nó. Trò chuyện thường không thay đổi; mỗi lệnh áp dụng một lượt.

**Bắt đầu bằng Probe.** Dán một trong các dòng sau, trên dòng riêng. Kiểm tra khả năng cục bộ mà không gọi mô hình. Dạng thứ hai hoạt động kể cả khi không có gợi ý gạch chéo.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Đánh giá văn bản.** Bắt đầu lệnh ngay ký tự đầu tiên, dùng khoảng trắng ngăn tùy chọn và để yêu cầu trên dòng tiếp theo. Máy chủ gửi văn bản đánh giá cùng chỉ dẫn cố định. Loại trừ trò chuyện trước, chỉ dẫn dự án và tệp đính kèm. Dùng kết nối mô hình Freehand DG thông thường của bạn. Thực hiện tối đa một lần gọi mô hình, không công cụ, tác nhân con, dự phòng hoặc tự thử lại. Đưa mọi yêu cầu hoặc điểm kiểm tra liên quan vào văn bản.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work và Verify trực tiếp.** Trong cuộc trò chuyện mới, gửi Work trước rồi Verify dưới dạng tin nhắn riêng trong cùng cuộc trò chuyện. Work thay một kết quả khớp nguyên văn trong văn bản bạn cung cấp và lưu ứng viên riêng trong cuộc trò chuyện cục bộ. Verify kiểm tra ứng viên đã lưu chính xác với văn bản mong đợi. Ví dụ Verify đã chứa mã băm cho mẫu này; với văn bản riêng, sao chép mã băm ứng viên từ biên nhận Work. Không lệnh nào gọi mô hình hoặc mở tệp dự án. Đừng dán bí mật vào các ví dụ này.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Tùy chọn | Ý nghĩa |
|---|---|
| `mode` | `review` cho đánh giá văn bản, `work` cho một thay thế nguyên văn, `verify` để kiểm tra kết quả đã lưu. |
| `wall` | Giới hạn thời gian lượt này: số nguyên dương theo sau `s` (giây) hoặc `m` (phút). |
| `calls`, `tools`, `agents` | Gồm cả ba. Dùng `1/0/0` cho Review, `0/1/0` cho Work hoặc Verify. Một thao tác trực tiếp là thao tác văn bản cục bộ, không phải quyền chạy công cụ. |
| `order`, `batch` | Chỉ bắt buộc Work và Verify. Bắt đầu mỗi tên bằng chữ cái hoặc chữ số ASCII; chỉ dùng chữ cái, chữ số, dấu gạch dưới hoặc gạch ngang (tối đa 64 ký tự). Dùng lại order, batch và allocation khi xác minh ứng viên đó. |
| `allocation` | Bắt buộc Work/Verify và cố định theo lệnh. Ba số nguyên dương: mili giây tổng thời gian thao tác, tổng thao tác máy chủ và tối đa lô Work. `30000:10:5` nghĩa là 30 giây, 10 thao tác và 5 lô. Work và Verify mới mỗi lần tốn một thao tác. Dùng lại kiểm tra đã lưu chính xác không tốn. |
| `require`, `tokens` | `require` tùy chọn trên Review liệt kê kiểm soát phân cách dấu phẩy mà máy chủ phải thực thi (ví dụ `timer,calls,tools,agents`). Bỏ `tokens`: giới hạn token cứng không được hỗ trợ. Kiểm soát bắt buộc không khả dụng trả HOLD. |

**Bế tắc và ngân sách.** Các quy tắc này áp dụng một lệnh trong một cuộc trò chuyện, không phải toàn dự án. Sau hai sửa chữa khác nhau không đạt kiểm tra, hoặc hai lô vẫn chưa kiểm tra, Work mới bị giữ. Vẫn có thể xác minh ứng viên hiện có nếu ngân sách cho phép. Khía cạnh ngân sách được dùng nhiều nhất kích hoạt một cảnh báo ở **70%** và chặn Work mới ở **85%**. Tại thời hạn tích lũy (**100%**), thao tác đang hoạt động không thể thành công. Hết hạn mức thao tác chặn thao tác mới tính phí; hết hạn mức lô chặn lô mới, không chặn Verify đủ điều kiện khác. Kiểm tra đã lưu chính xác vẫn có thể dùng lại. Work/Verify chung của dự án và ngân sách toàn dự án không được hỗ trợ.

**Đọc biên nhận.** `FINISHED` nghĩa là máy chủ hoàn tất bước; Verify có thể báo không khớp, và kể cả khớp chính xác không phải phê duyệt phát hành. `HOLD` nghĩa là thiếu điều kiện hoặc máy chủ từ chối bước. Kiểm tra dòng đầu, xóa tệp đính kèm, dùng cùng order, batch và mã băm cho Verify. Nếu kỹ năng cá nhân cùng tên, không bản nào chạy; giải quyết xung đột tên trước khi thử lại. `TIMEOUT` hoặc `CANCELLED`: đợi dọn dẹp cục bộ trước khi gửi lại; máy chủ không thể xác nhận khi nhà cung cấp dừng. `BUDGET_STOP`: kiểm tra kết quả đã lưu nếu được phép thay vì thử lại lô bị chặn. `INCOMPLETE` hoặc `ERROR`: xem biên nhận; phân bổ đã lưu, bị gián đoạn không đặt lại khi mở lại. Đừng thử lại công việc không đổi hoặc bắt đầu lệnh mới chỉ để đặt lại giới hạn.

**Bằng chứng bàn giao có thể xác minh (tùy chọn, từ 0.1.6-win.4).** Các lệnh cục bộ ghi lại điều được yêu cầu, điều được đánh giá và người quyết định. Không bao giờ gọi mô hình hoặc mạng, không ghi gì trừ khi bạn gửi lệnh. Mỗi lệnh ghi biên nhận máy chủ với phần **Bằng chứng** hiện dấu vân tay; chấp nhận vẫn HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` ghi dấu vân tay SHA-256 của yêu cầu, phạm vi đã khai báo, các mục loại trừ và trạng thái dự án (Git HEAD, thay đổi và các tệp đã chọn). Thêm `"review":"<run>"` để liên kết biên nhận Review đã hoàn tất. Máy chủ hoàn thành quan sát ban đầu có giới hạn về không gian làm việc trước khi gửi yêu cầu đến mô hình và ghi nhận một lần quan sát riêng khi kết thúc. Thời hạn của mô hình không được gia hạn. Việc niêm phong yêu cầu các quan sát lúc bắt đầu, kết thúc và niêm phong nhất quán và đầy đủ; thay đổi trong khi đánh giá hoặc trước khi niêm phong gây ra sai khác, còn quan sát không khả dụng, không nhất quán hoặc chưa hoàn thành khiến bằng chứng không hoàn chỉnh. Từ chối phê duyệt bằng chứng đã liên kết khi đánh giá chưa hoàn tất, bằng chứng đã lỗi thời, sai khác hoặc không hoàn chỉnh. Đầu vào đã gửi tới mô hình, trạng thái không gian làm việc được quan sát và phạm vi niêm phong là các thông tin riêng biệt; một tệp có trong bản niêm phong không chứng minh mô hình đã đánh giá tệp đó. Bản niêm phong độc lập là `CAPTURED`, không phải đánh giá của mô hình.
- `evidence=status` so sánh niêm phong mới nhất (hoặc `{"seal":"<run>"}`) với dự án hiện tại và đánh dấu bằng chứng **lỗi thời** nếu commit, thay đổi cây làm việc hoặc tệp đã đánh giá thay đổi. Thêm `{"requirement":"..."}` để kiểm tra yêu cầu vẫn là yêu cầu đã niêm phong.
- `evidence=approve` với `{"decision":"approved"}` hoặc `{"decision":"rejected"}` ghi nhận quyết định của người vận hành cục bộ riêng biệt với kết quả máy chủ. Biên nhận liên kết thời gian UTC, nguồn thao tác cục bộ, bản niêm phong chính xác, đánh giá được liên kết (nếu có), dấu vân tay bằng chứng và các bản ghi tư vấn hiện hành. Danh tính không được xác thực độc lập; bản ghi cũ giữ nguyên thông tin quy thuộc ban đầu. Không thể phê duyệt các đánh giá đã liên kết bị lỗi thời, sai khác, không hoàn chỉnh hoặc chưa hoàn tất, cũng như khi lần kiểm tra tư vấn mới nhất chưa hoàn chỉnh. Các kiểm tra tư vấn chưa từng chạy là tùy chọn. Quyết định không ủy quyền hợp nhất trên GitHub.
- Dùng `evidence=acknowledge` với `seal`, biên nhận `check` và ID `finding` chính xác lấy từ `evidence=status`, có thể thêm `note`. Xác nhận là chấp nhận phát hiện cụ thể đã ghi nhận, không phải xác nhận phát hiện đã được xử lý hay phê duyệt bàn giao. Kiểm tra hoặc bản niêm phong mới không kế thừa xác nhận đó. Xác nhận là tùy chọn; kiểm tra chưa hoàn chỉnh vẫn chặn phê duyệt.
- `evidence=checkwash` thực hiện các kiểm tra tính toàn vẹn kiểm thử cục bộ thử nghiệm hiện có, không phải công cụ CheckWash gốc. `evidence=checkwashrun` gọi tường minh CheckWash 0.13.2 đi kèm; cung cấp `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` hoặc chọn Chạy CheckWash trong ngăn bằng chứng. Yêu cầu bản niêm phong Git hiện hành và sạch, các byte thô đã commit chính xác, phạm vi tổ tiên không rỗng và kho đối tượng Git for Windows thông thường được hỗ trợ. Cả hai ID commit phải đầy đủ và viết thường. Bản sao cục bộ dùng một lần loại trừ nội dung bị bỏ qua và chưa được theo dõi, dùng môi trường đã làm sạch và đường dẫn Git cố định, đồng thời không bao giờ tải phát hiện lên. Áp dụng thời hạn dùng chung 30 giây, giới hạn 6.000 đối tượng/đường dẫn, giới hạn đối tượng/pack 32 MiB, giới hạn đầu ra 256 KiB và giới hạn 200 phát hiện. Kho shallow/alternate/promisor, worktree liên kết, reparse point, submodule, bộ lọc hoặc mã hóa chưa xác minh, đầu vào không thể đọc và phạm vi không được hỗ trợ hoặc rỗng bị từ chối hoặc được đánh dấu rõ là không hoàn chỉnh/không áp dụng. Kết quả đã được chấp nhận để xử lý nhưng không hoàn chỉnh sẽ chặn phê duyệt cho đến khi chạy lại và hoàn tất. Kết quả đạt của công cụ gốc vẫn có thể chứa phát hiện tư vấn; không có phát hiện không chứng minh tính đúng đắn hoặc việc mục tiêu thực sự đã được kiểm tra.
- `evidence=offscript` nhập bản ghi do người vận hành cung cấp, liên kết chính xác với bản niêm phong. Định dạng cũ `commit` và `result` (`PASS` hoặc `FAIL`) vẫn được hỗ trợ. `record` mở rộng chứa `base`, `head`, `exit_code`, `contract_sha256` tùy chọn và `adapter` (schema_version, gate, version, verdict và findings). Mã băm thực tế của bản ghi và bộ chuyển đổi được phân biệt với mã băm bên ngoài được khai báo. Bộ chuyển đổi mã nguồn không phụ thuộc tác vụ `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` xuất giao thức OffScript v1 (allow/0, flag/1, error/2); không hỗ trợ hợp đồng tác vụ. Kết quả của cổng kiểm tra không phải phê duyệt; nguồn gốc dữ liệu nhập do người vận hành cung cấp, không được xác minh độc lập. Không bao gồm tập dữ liệu mù hoặc chấm điểm.
- Ngăn bằng chứng cung cấp cùng các thao tác cục bộ, gồm CheckWash gốc và xác nhận phát hiện. Mở ngăn, trò chuyện thông thường, phát lại hoặc nhập bằng chứng không bao giờ khởi chạy công cụ. Có thể hủy kiểm tra đang chạy mà không làm gián đoạn công việc trò chuyện không liên quan.
- `evidence=export` ghi **báo cáo cục bộ sẵn sàng cho PR** (Markdown) liên kết commit đã niêm phong vào thư mục cuộc trò chuyện, dưới `delivery-guard-evidence/`. Thêm `{"preview": true}` để xem báo cáo không ghi. Lưu cần `"expected_digest"`, SHA-256 báo cáo xem trước; nếu bằng chứng đổi kể từ xem trước, từ chối lưu, không ghi gì, và bạn xem trước báo cáo đã đổi lại, để tệp lưu đúng nội dung xem trước. Thêm `{"pull_request":12}` để gắn nhãn pull request; nếu không, tệp là bản dự phòng cục bộ ghim commit. Token, bí mật và đường dẫn tuyệt đối cục bộ được loại bỏ, nhưng che dữ liệu theo khả năng tốt nhất: xem trước báo cáo và kiểm tra trước chia sẻ. Không tải lên hoặc ghi gì lên GitHub.

**Ngăn bằng chứng bàn giao.** Mở với nút **Bằng chứng** trong tiêu đề cuộc trò chuyện hoặc **Xem bằng chứng** trên biên nhận Delivery Guard. Nằm cạnh cuộc trò chuyện vẫn hiển thị, trong cả 20 ngôn ngữ và bốn chủ đề. Hiện bằng chứng hiện hành, lỗi thời hoặc chưa hoàn chỉnh, kết quả máy chủ (Đã ghi nhận hoặc kết quả đánh giá liên kết) riêng với quyết định của bạn (Chờ, Phê duyệt hoặc Từ chối), và dữ liệu đầu vào niêm phong, với dấu vân tay và phạm vi dưới **Dấu vân tay và chi tiết phạm vi**. Dưới **Kiểm tra tư vấn** (đánh dấu **Không phải phê duyệt**) bạn có thể chạy kiểm tra toàn vẹn kiểm thử và đính kèm bản ghi OffScript. Nút **Kiểm tra trạng thái hiện tại**, **Bản niêm phong mới...**, **Ghi nhận phê duyệt...**, **Từ chối...** và **Xuất...** chạy cùng thao tác cục bộ như lệnh nhập; **Xuất...** hiện xem trước báo cáo cục bộ sẵn sàng cho PR trước khi lưu hoặc sao chép. Phê duyệt và từ chối chỉ khi bạn xác nhận. **Xem bằng chứng** trên biên nhận mở niêm phong riêng; trên biên nhận đánh giá mở niêm phong mới nhất liên kết đánh giá đó. Yêu cầu và xác nhận ngăn gắn với cuộc trò chuyện và niêm phong hoặc đánh giá đã chọn, nên chuyển cuộc trò chuyện, niêm phong hoặc đánh giá không bao giờ hiện hoặc đổi bằng chứng của cuộc trò chuyện hoặc lựa chọn khác. Trên biên nhận chưa có niêm phong, **Xem bằng chứng** hiện **Không có bản niêm phong cho đánh giá này** và chọn sẵn đánh giá trong biểu mẫu niêm phong, thay vì hiện niêm phong không liên quan sau. Trước niêm phong đầu tiên, ngăn liệt kê biên nhận đánh giá có thể liên kết.

Bằng chứng ở trong cuộc trò chuyện nơi được niêm phong. Dấu vân tay chứng minh nội dung không đổi; không phải phê duyệt.

### Phiên bản và lịch sử phát hành

Bản phát hành được đặt tên `<upstream version>-win.<n>` và gắn thẻ `v<version>`. Ví dụ `0.1.3-win.3` là bản dựng Windows thứ ba của FreeHand v0.1.3.

| Phiên bản | Ngày | Thay đổi chính |
|---|---|---|
| 0.1.3-win.1 | 9 Dec 2026 | Bản dựng Windows gốc đầu tiên của FreeHand v0.1.3, cập nhật từ kho này |
| 0.1.3-win.2 | 9 Dec 2026 | Khay khi đóng, Giới thiệu Freehand DG, Cài đặt → GitHub, trình cài MCP, trình cài kỹ năng. Sửa: cửa sổ cmd khi khởi động, nhóm mô hình trùng, danh sách không đọc được, xóa kỹ năng |
| 0.1.3-win.3 | 9 Dec 2026 | Nhập… gửi `.zip` đến trình cài kỹ năng và từ chối tệp nhị phân. CI điều khiển trang Kỹ năng |
| 0.1.3-win.4 | 9 Dec 2026 | **Trợ giúp → Hướng dẫn Freehand DG** (`F1`) và Cài đặt → **Hướng dẫn Freehand DG**: hướng dẫn này trong trình xem ngoại tuyến có sơ đồ. Tiếng Hebrew (עברית) trong Cài đặt → Giao diện → Ngôn ngữ |
| 0.1.4-win.1 | 9 Dec 2026 | Dựa trên FreeHand v0.1.4: sửa bảo mật token trong cookie, toán và xem trước ảnh, hoàn tác giữ chỉnh sửa. Bản vá Windows chuyển sang worker MCP CLI đi kèm; `freehand acp` chưa khả dụng |
| 0.1.4-win.2 | 9 Dec 2026 | `freehand acp` (phiên ACP) hoạt động trên Windows. Hebrew nay bao phủ menu máy tính, khay, hộp thoại và Giới thiệu, thêm 138 chuỗi và hướng dẫn Hebrew (phải sang trái trong trình xem) |
| 0.1.4-win.3 | 9 Dec 2026 | ACP: sửa timeout ghi chặn Windows và kiểm thử tiến trình/đường dẫn/khóa; cả hai bộ ACP upstream bắt buộc trong CI Windows. |
| 0.1.5-win.1 | 10 Dec 2026 | Dựa trên FreeHand v0.1.5: thu gọn dự phòng, an toàn chuỗi escape và sao chép chuột terminal tốt hơn, `~/.freehand` riêng tư, sửa MCP và hoàn tác. Chuyển bản vá Windows; kiểm tra thư mục chính riêng không còn làm lỗi Windows; Hebrew cho ghi chú thu gọn mới |
| 0.1.5-win.2 | 11 Dec 2026 | Bản giao diện: Hướng dẫn mở tối không lóe trắng, Hebrew mọi chuỗi, trang phải sang trái trong Hebrew, chủ đề CAB Parchment và Omarchy (Tokyo Night), cửa sổ Giới thiệu được thiết kế |
| 0.1.5-win.3 | 11 Dec 2026 | Cập nhật tự động âm thầm (kiểm tra, tải nền, khởi động lại để cập nhật, cài khi thoát) hai công tắc trong Cài đặt, cửa sổ cập nhật thay hộp thông báo. Bộ chọn mô hình Hebrew giữ khoảng cách sau biểu tượng; Giới thiệu rộng hơn không nút Đóng |
| 0.1.5-win.4 | 11 Dec 2026 | **Cài đặt → Chung → Khởi động** (tối đa hóa, toàn màn hình), giữ vị trí cửa sổ tốt hơn; cửa sổ **Có gì mới** sau cập nhật và từ **Trợ giúp → Có gì mới**, với thay đổi FreeHand gốc và bản này cho từng bản kể từ phiên bản của bạn; hướng dẫn này cập nhật |
| 0.1.5-win.5 | 12 Dec 2026 | Kiểm tra cập nhật mỗi giờ khi mở (trước bốn giờ), và sau ngủ. Hậu trường: cách dựng, kiểm tra và công bố cập nhật (chuẩn bị nguồn dựa overlay, kiểm tra định danh nguồn, công cụ dựng ghim, công bố nháp trước). Không thay đổi hoạt động ứng dụng |
| 0.1.5-win.6 | 12 Dec 2026 | Tăng cường bảo mật: MCP từ xa không nhận thông tin xác thực ở địa chỉ khác hoặc qua HTTP thuần, thêm MCP cài đúng nội dung xác nhận, nhập kỹ năng nghiêm ngặt hơn, bí mật Windows chỉ trong Credential Manager, siêu dữ liệu cập nhật nghiêm ngặt hơn và ghi chú rõ trình cài chưa ký. Không có tính năng mới |
| 0.1.5-win.7 | 15 Dec 2026 | Kho chuyển sang **adadp/freehand-windows** (liên kết, Giới thiệu và địa chỉ cập nhật trỏ đến đó; bản cài tiếp tục cập nhật). Cửa sổ **Có gì mới** sau cập nhật nay giống cửa sổ đầy đủ **Trợ giúp → Có gì mới**, mọi bản bên trái. Mọi thanh cuộn giống thanh mảnh nhẹ của điều hướng Cài đặt. Không đổi gì khác |
| 0.1.5-win.8 | 15 Dec 2026 | Thanh cuộn mảnh, không mũi tên toàn ứng dụng. Trong **Có gì mới**, thanh cuộn chi tiết sát cạnh cửa sổ, danh sách phát hành có thêm khoảng cách cạnh thanh cuộn. Chủ đề tương phản Windows giữ thanh cuộn gốc. |
| 0.1.6-win.1 | 20 Dec 2026 | Dựa trên FreeHand v0.1.6. Thêm Delivery Guard 0.3.0, menu ngữ cảnh Windows và làm mới cache Anthropic tùy chọn. Sửa thao tác thư mục Windows và phát hiện cuộc trò chuyện đã đặt tên hoặc ghim. |
| 0.1.6-win.2 | 22 Dec 2026 | Thương hiệu Freehand DG, biểu tượng dải ruy băng, xem trước Delivery Guard và đánh giá diff Git đã chọn, cải thiện chọn tệp và Thay đổi điểm kiểm tra, cuộc trò chuyện nháp đặt tên và thiết lập Git for Windows tùy chọn. |
| 0.1.6-win.3 | 24 Dec 2026 | Hình dải ruy băng Freehand DG trên trang chào mừng, hoàn tất và tiêu đề Setup, và trên Setup cùng trình gỡ cài đặt. Delivery Guard Review chấp nhận đăng nhập ChatGPT đã lưu, có thể làm mới trong xem trước ngoại tuyến và gia hạn token hết hạn khi Gửi tường minh. Đánh giá giữ kết nối và tài khoản xem trước; đăng xuất hoặc thay kết nối trước Gửi sẽ dừng thay vì dùng thông tin xác thực khác. Định danh cài đặt, thư mục, lối tắt và tên tệp Setup không đổi. |
| 0.1.6-win.4 | 24 Dec 2026 | Trang chào mừng hiện khẩu hiệu hai dòng "Give your AI agents a free hand." / "Keep the final say.", với chữ Hebrew tương ứng trong tiếng Hebrew. Tệp Setup tên `Freehand-DG-Windows-<version>-x64-Setup.exe`; bộ cập nhật vẫn chấp nhận tên cũ. Delivery Guard thêm lệnh bằng chứng cục bộ tùy chọn: dấu vân tay biên nhận SHA-256, tách kết quả máy chủ và phê duyệt con người, đánh dấu bằng chứng lỗi thời, báo cáo cục bộ sẵn sàng cho PR có xem trước, kiểm tra toàn vẹn kiểm thử cục bộ (thử nghiệm) và bản ghi OffScript tùy chọn do người vận hành cung cấp. Niêm phong có thể liên kết biên nhận đánh giá Delivery Guard; nếu không là ghi nhận trạng thái (`CAPTURED`). Bằng chứng chưa hoàn chỉnh từ chối an toàn. Ngăn Bằng chứng bàn giao có thể thu gọn hiện cạnh cuộc trò chuyện. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 Dec 2026 | Dựa trên Microsoft FreeHand v0.2.0 Preview với ConPTY gốc. DG dùng hồ sơ `.freehand-dg` riêng. Cuộc trò chuyện cũ ở nguyên chỗ không nhập tự động. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 Dec 2026 | Giao diện, hướng dẫn và Có gì mới có chín ngôn ngữ. Cài mới mặc định dùng thư mục DG riêng. Setup kiểm tra tiến trình DG đang chạy. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 30 Dec 2026 | An toàn hoàn tác, 13 ngôn ngữ, trình cài đặt ký số và bản ghi chấp nhận độc lập. |
| 0.2.2-win.1 | 30 Dec 2026 | Chuyển nền Microsoft v0.2.2, hỗ trợ 20 ngôn ngữ và lưu trữ điểm kiểm tra có giới hạn; giữ bảo vệ DG. |
| 0.2.2-win.2 | 2026-12-31 | Liên kết đánh giá Delivery Guard và quy thuộc quyết định cục bộ, xác nhận phát hiện, bằng chứng CheckWash và OffScript tùy chọn, sửa ghi chú bộ cập nhật. |
| 0.2.2-win.3 | 2026-12-31 | Biên nhận Delivery Guard rõ ràng hơn, phân biệt kết quả, nguồn gốc chính xác của quyết định cục bộ và khả năng phê duyệt hiện tại. Chi tiết kỹ thuật vẫn khả dụng; các lần đọc trạng thái thụ động vẫn được kiểm toán mà không làm tràn cuộc trò chuyện. |
| 0.2.2-win.4 | 2027-01-01 | Bổ sung tiếng Ả Rập và Hindi, nâng số ngôn ngữ hỗ trợ cho giao diện máy tính, hướng dẫn, lịch sử phát hành, khả năng tiếp cận và hình minh họa chào mừng lên 20. Thiết kế lại Dùng thử Delivery Guard với thẻ ví dụ rõ ràng, khoảng cách tốt hơn, tiêu điểm bàn phím và kiểu dáng theo chủ đề. Các lệnh hệ thống không dùng được khi hộp thoại modal mở sẽ bị vô hiệu hóa và khôi phục khi đóng. |

### Nơi lưu dữ liệu và bí mật

| Vị trí | Nội dung |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (hoặc `%FREEHAND_HOME%`) | Phiên, `config.json` (cài đặt và máy chủ MCP), `auth.json` (đăng nhập mô hình và khóa), `skills\`, `AGENTS.md`, ảnh chụp trạng thái |
| Windows Credential Manager, `Freehand/<NAME>` | Bí mật do trình cài MCP lưu. `config.json` chỉ giữ `${secret:NAME}` |
| Kho riêng của gh | Token GitHub. Freehand DG đọc bằng `gh auth token` khi cần |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Tùy chọn máy tính: vị trí cửa sổ, phím tắt, `minimizeToTray` |

### Giới hạn đã biết

- Shell mô hình là Git Bash, đường dẫn dạng `/c/...`.
- Máy chủ MCP thường trực khởi động lại mỗi lần gọi.
- ACP trên Windows ghi đến client bằng thao tác ghi chặn, nên client dừng đọc có thể làm treo; trên Linux và macOS nó phát hiện và dừng.
- Trong terminal hỗ trợ ảnh clipboard, Ctrl+V có thể đính kèm ảnh khi không dán văn bản. Terminal màu thực sử dụng các màu được hỗ trợ.
- Trình cài MCP chạy mã máy chủ, nên chỉ thêm máy chủ tin cậy. Chỉ hỗ trợ gói stdio và máy chủ từ xa, và lệnh suy đoán từ kho có thể cần sửa.
- Cài bằng winget có thể yêu cầu quyền Windows và Freehand DG có thể cần khởi động lại để thấy công cụ mới.
- Kiểm tra ghi chú phát hành GitHub để biết trạng thái ký của phiên bản bạn dùng.
- Hộp thông báo khôi phục gốc được dịch nhưng bố cục trái sang phải (cập nhật có cửa sổ riêng). Ngày viết theo kiểu tiếng Anh và mô hình trả lời bằng ngôn ngữ nó viết.

---


**Tin cậy bản phân phối:** Kiểm tra ghi chú phát hành GitHub để biết trạng thái ký của trình cài; không giả định đã ký. Kiểm tra SHA-256 và SHA-512 xác minh tính toàn vẹn đối chiếu siêu dữ liệu phát hành đáng tin, không xác minh danh tính nhà phát hành độc lập. Thông tin xác thực Windows dùng Credential Manager; lưu văn bản thuần chỉ dành cho kiểm thử tường minh. Kết nối MCP từ xa mang thông tin xác thực cần HTTPS trừ loopback cục bộ.

## 3. Quy trình làm việc khuyến nghị

### 3.1 Làm việc trên kho GitHub

1. Đăng nhập một lần: Cài đặt → **GitHub** → **Đăng nhập GitHub**. Nhập mã được hiện, rồi chọn **Thiết lập thông tin xác thực Git**.
2. Clone kho trong terminal, ví dụ `git clone https://github.com/<owner>/<repo>`.
3. Trong ứng dụng, chọn **Tệp → Mở thư mục…** (`Ctrl+O`) và chọn bản clone. Trả lời câu hỏi tin cậy.
4. Bắt đầu **Cuộc trò chuyện mới** trong dự án và mô tả tác vụ. Xem kết quả trong **Thay đổi**.
5. Dùng menu **Thao tác Git…** trong tổng quan không gian làm việc để commit và push, hoặc **Commit, push & PR** để mở pull request bằng `gh`.

```mermaid
flowchart LR
    A["Cài đặt → GitHub:<br/>đăng nhập, thiết lập thông tin xác thực Git"] --> B["git clone"]
    B --> C["Tệp → Mở thư mục…"]
    C --> D["Cuộc trò chuyện mới:<br/>mô tả tác vụ"]
    D --> E["Đánh giá thay đổi"]
    E --> F["Thao tác Git…:<br/>Commit, push & PR"]
```

### 3.2 Thêm máy chủ MCP từ danh mục

1. Mở Cài đặt → **Máy chủ MCP** và cuộn đến **Thêm từ danh mục / kho lưu trữ**.
2. Nhập tên hoặc dán URL kho GitHub, rồi chọn **Tìm kiếm** và **Chọn** kết quả.
3. Chọn cách chạy trong **Chạy bằng**, và điền cài đặt liệt kê.
4. Chọn **Đánh giá và thêm…**. Kiểm tra chính xác lệnh và nguồn, rồi **Thêm và kiểm tra**.
5. Trong cuộc trò chuyện mới, yêu cầu mô hình dùng máy chủ. Nó tự liệt kê công cụ máy chủ.

### 3.3 Cài đặt và dùng kỹ năng

1. Mở Cài đặt → **Kỹ năng** → **Cài đặt…**.
2. Chọn **Chọn tệp .zip…** và chọn `.zip` kỹ năng, hoặc dán URL GitHub và chọn **Đọc**.
3. Trong xem trước, đánh dấu kỹ năng muốn dùng rồi chọn **Cài đặt**. Nếu dùng **Nhập…** với `.zip`, sẽ có cùng bản xem trước.
4. Trong cuộc trò chuyện, nhập `/android-kotlin` để yêu cầu mô hình dùng kỹ năng. Hoặc chỉ mô tả tác vụ Android và mô hình đọc kỹ năng khi phù hợp.
5. Để xóa sau, dùng **Xóa…** cạnh kỹ năng. Xóa toàn thư mục sau khi xác nhận.

```mermaid
flowchart TD
    A["Cài đặt → Kỹ năng"] --> B{"Nguồn"}
    B -- "zip" --> C["Cài đặt… → Chọn tệp .zip…"]
    B -- "URL GitHub" --> D["Cài đặt… → dán URL → Đọc"]
    C --> E["Xem trước: đánh dấu kỹ năng"]
    D --> E
    E --> F["Cài đặt"]
    F --> G["Cuộc trò chuyện: /android-kotlin<br/>hoặc mô tả tác vụ"]
```

### 3.4 Vòng lặp đánh giá và sửa

Freehand DG không hỏi trước khi chạy lệnh. Bạn giữ quyền kiểm soát bằng cách đánh giá diff và hoàn tác lượt.

1. Yêu cầu thay đổi, ví dụ "Thêm kiểm thử cho trình phân tích cú pháp".
2. Khi lượt kết thúc, mở **Thay đổi** (chip trong tiêu đề) để xem thay đổi.
3. Trên một tệp, chọn **Bình luận / phản hồi** và mô tả điều nên khác. Nội dung đi vào bản nháp. Thêm bình luận rồi gửi.
4. Nếu một lượt sai, dùng **Hoàn tác những thay đổi này** hoặc **Hoàn nguyên tệp này…**.
5. Lặp lại đến khi diff đúng, rồi commit.

### 3.5 Luôn cập nhật

1. Không làm gì: ứng dụng âm thầm kiểm tra 15 giây sau khởi động rồi mỗi giờ khi mở, và tải bản mới trong nền (cả hai công tắc trong Cài đặt → **Chung** → **Cập nhật**). Để kiểm tra ngay, dùng **Trợ giúp → Kiểm tra cập nhật…**.
2. Khi tải sẵn sàng, thông báo trên chân thanh bên hiện **Bản cập nhật đã sẵn sàng**. Chọn **Khởi động lại để cập nhật**, hoặc thoát Freehand DG sau khi hoàn thành công việc: cập nhật cài nếu dịch vụ nền có thể dừng an toàn. Lưu bản nháp và công việc trước. Khi tắt tải tự động, thông báo **Có bản cập nhật** và cung cấp **Tải xuống**.
3. Sau cập nhật, **Có gì mới** mở một lần, liệt kê mọi bản với bản mới nhất được chọn. Mở lại từ **Trợ giúp → Có gì mới**.
4. Kiểm tra phiên bản trong **Trợ giúp → Giới thiệu Freehand DG**.

---

## 4. Khắc phục sự cố

| Vấn đề | Cách thử |
|---|---|
| SmartScreen cảnh báo trình cài đặt | Kiểm tra trạng thái ký và SHA-256 của bản phát hành. Dừng nếu không khớp hoặc tổ chức chặn trình cài đặt. |
| "Git for Windows' bash.exe was not installed" | Cài Git for Windows, hoặc đặt `FREEHAND_BASH` thành đường dẫn đầy đủ tới `bash.exe` của nó |
| Không tìm thấy công cụ mới cài bằng winget | Khởi động lại Freehand DG để nhận PATH mới |
| Đã thêm máy chủ MCP nhưng không trả lời | Kiểm tra cài đặt ở bước đánh giá và xem Node.js, uv hoặc Docker đã cài chưa. Xóa dưới Cài đặt → **Máy chủ MCP** rồi thêm lại |
| Máy chủ MCP GitHub không bật | Đăng nhập trước trong Cài đặt → **GitHub**. Nếu máy chủ khác tên `github`, xóa nó |
| Freehand DG mở tối đa hóa hoặc toàn màn hình khi bạn không muốn | Tắt Cài đặt → **Chung** → **Khởi động**. `F11` thoát toàn màn hình và bỏ tối đa hóa đưa cửa sổ về kích thước trước |
| Cửa sổ Có gì mới hiện lại hoặc bạn muốn mở lại | Hiện một lần sau cập nhật, hoặc hiện lại nếu đánh dấu **Hiện lại ở lần khởi động tiếp theo** trước khi đóng. Mở bất kỳ lúc nào từ **Trợ giúp → Có gì mới** |
| Cửa sổ biến mất khi đóng | Nó ở khay (mặc định bật). Nhấp biểu tượng khay hoặc tắt Cài đặt → **Chung** → **Thu nhỏ vào khay khi đóng** |
| Mô hình thay đổi tệp ngoài ý muốn | Dùng **Hoàn tác những thay đổi này**, **Hoàn nguyên tệp này…**, hoặc tua lại trước một trong các tin nhắn của bạn |

---

*Bản dựng Windows cộng đồng do ADADP AI duy trì. Không liên kết với Microsoft.*
