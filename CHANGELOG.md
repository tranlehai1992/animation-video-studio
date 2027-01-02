# Changelog

Các thay đổi dưới đây được ghi nhận từ những commit và kết quả kiểm thử thực tế. Không dùng số issue để thay thế việc cập nhật mã nguồn.

## Unreleased — Tài liệu

- 02/01/2027: thêm [ghi chú thiết kế explainer bằng code](docs/explainer-video-patterns.md), phân loại recipe, cổng kiểm chữ/obstacle và tiêu chí pilot GLB từ Blender sang WebGL; nghiên cứu mã/tài liệu, chưa chạy engine mới hoặc đổi ZIP.

- 31/12/2026: thêm checklist công bố AI trên Facebook đối với giọng tổng hợp nghe tự nhiên, theo cập nhật Meta 02/12/2026; phân biệt quyền sử dụng và khai báo nền tảng.
- Bổ sung [Playbook kịch bản drama MXH v1.0](docs/drama-script-playbook.md) để tham khảo khi xây dựng nội dung mode 07. Không thay đổi renderer, source skill hay ZIP v1.1.

## v1.1 — 2026-12-31

[Commit nâng cấp v1.1](https://github.com/tranlehai1992/animation-video-studio/commit/265451cc4e2e158b55e9162fe0e5e08ddce4bb71) · [ZIP hiện hành](Animation-Video-Studio-v1.1.zip)

### Added
- 3 dạng mới: sitcom 2D, POV cảm xúc 2D, POV drama 2D; tổng 7 dạng sản xuất trên 4 renderer.
- Storyboard mẫu, rig nhân vật đa tư thế, renderer theo shot, cache kiểm tra fingerprint.
- Mixer Foley/ambience theo frame, âm thanh liên tục qua điểm cắt, giảm nền theo thoại.
- Ba video mẫu câm chạy thật cho các mode mới.

### Improved
- Timeline đo thời lượng WAV, hỗ trợ nhiều người nói và cảnh im lời.
- Camera 2D chuyển động subpixel, cố định scale/phụ kiện nhân vật, kiểm tra tư thế nằm và đạo cụ.
- Hướng dẫn kể chuyện, nhịp hài, kiểm tra âm thanh và quyền sử dụng asset/voice.

### Verified
- 7 MP4 mẫu decode toàn bộ; 3 mode mới smoke test 30 frame và full sample.
- Kiểm thử đo timeline và xuất H.264/AAC với tín hiệu kỹ thuật, không phải bản narration.
- [Chi tiết kết quả](animation-video-studio/demos/TEST-RESULTS.md).

### Maintenance
- [Dọn ZIP cũ](https://github.com/tranlehai1992/animation-video-studio/commit/e4218fed1fde586e460d40956c05ca6f856314e4): chỉ giữ ZIP mới nhất trên main; source và lịch sử commit được lưu nguyên.

## v1.0 — 2026-12-31

[Commit mã nguồn duy trì](https://github.com/tranlehai1992/animation-video-studio/commit/9d378deeac1fbd5b8be3a78a69c7282efa90d1d9)

- Phát hành 4 phong cách: 2D minh họa, 2.5D ghép lớp, Blender 2.5D tích hợp, Three.js/WebGL.
- Hướng dẫn sản xuất, starter renderer, demo, smoke test và đóng gói ZIP.
- Mã nguồn theo dõi bằng Git, không chỉ lưu file ZIP.

## Góp ý
Khi phát hiện lỗi thực sự, gửi quy trình tái hiện, mode, thông số môi trường và log tại [Issues](https://github.com/tranlehai1992/animation-video-studio/issues). Đề xuất cải tiến có thể được ghi nhận thành issue riêng khi có phạm vi và tiêu chí kiểm thử. Khi sửa, liên kết commit với issue thật.
