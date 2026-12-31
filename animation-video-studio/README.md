# Animation Video Studio · Bộ skill dựng video 4 phong cách
Version 1.0 — Portable skill, Vietnamese guide.

Cách dùng: gửi ZIP này cho người dùng Dot khác. Họ đính kèm ZIP vào cuộc trò chuyện với Dot, nói:
> Hãy đọc toàn bộ SKILL.md trong ZIP Animation Video Studio, giải nén trên máy dựng của bạn, chạy thử một phong cách phù hợp, và dùng các hướng dẫn trong đó cho các video của tôi. Khi tôi đưa chủ đề mới, hãy dựng bản MP4 hoàn chỉnh bằng phong cách tôi chọn, có lời đọc tiếng Việt, ví dụ minh họa và kiểm tra chất lượng.

Nếu môi trường Codex hỗ trợ cài skill thư mục, người dùng có thể cài folder animation-video-studio theo quy trình được chính môi trường hỗ trợ. Việc gửi ZIP không tự động cài đặt skill vào mọi Dot hoặc cấp máy tính, phần mềm hay quyền truy cập. Nếu Dot không có môi trường thực thi, nó cần được kết nối hoặc dùng renderer được phép. Không cần API trả phí cho pipeline CPU này, nhưng công cụ, dung lượng và quyền tải dependency tùy tài khoản.

Bốn phong cách: 01 2D minh họa, 02 2.5D ghép lớp, 03 2.5D Blender tích hợp, 04 3D bằng code (Three.js/WebGL). SKILL.md là phần điều phối; references/ hướng dẫn từng mode; scripts/ các tiện ích; assets/ rig gốc và mã dựng mẫu. Modules production-examples là mã học tập từ bản thành phẩm và cần điều chỉnh, không phải plug-in một nút bấm. Template 01–03 là starter tái xây dựng; 04 chứa scene production đầy đủ. Video minh họa trong thư mục demos/ chỉ là smoke test không có narration, không đại diện độ hoàn thiện video mới. 

Không đóng gói giọng đọc, weights, logo cá nhân, lịch sử chat, thông tin tài khoản hay asset bên ngoài chưa rõ giấy phép. Font Inter kèm OFL. Các dependency bên ngoài cần được tải riêng và tuân thủ giấy phép tương ứng.

## Chạy thử nhanh
Cài Python dependencies từ requirements.txt trong môi trường riêng nếu cần. Cần FFmpeg/ffprobe, và Blender cho 02/03, hoặc Node + npm ci trong assets/webgl cho 04. Sau đó chạy:
```sh
python3 scripts/smoke.py --mode 01 --out work/smoke-01 --frames 30
```
Đổi 01 → 02, 03 hoặc 04. Thư mục --out phải mới/rỗng. Clip kỹ thuật này không có tiếng; khi sản xuất phải render toàn bộ timeline có giọng đọc đã kiểm tra.
