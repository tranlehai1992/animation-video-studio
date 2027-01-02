# Animation Video Studio v1.1
Bộ skill dựng video hoạt hình từ một chủ đề cho Dot và các trợ lý AI có môi trường thực thi.

**[⬇ Tải toàn bộ skill v1.1 (ZIP)](./Animation-Video-Studio-v1.1.zip)**

## 7 dạng sản xuất · 4 renderer

| Mã | Dạng video | Phù hợp |
|---|---|---|
| 01 | Hoạt hình 2D minh họa | Kiến thức đời sống, sơ đồ đơn giản |
| 02 | Hoạt hình 2.5D ghép lớp | Bối cảnh 3D và nhân vật 2D |
| 03 | Hoạt hình 2.5D Blender tích hợp | Cơ chế, máy móc, mô hình cắt lớp |
| 04 | Hoạt hình 3D bằng code (Three.js/WebGL) | Kể chuyện, diễn xuất, góc máy linh hoạt |
| 05 | 2D sitcom hài | Nhân vật cố định, tình huống đời thường, cú chốt hài |
| 06 | 2D POV kể chuyện cảm xúc | Độc thoại, diễn biến, dư âm cảm xúc |
| 07 | 2D POV drama gay cấn | Hook, xung đột, manh mối, cú lật, kịch bản dài 3–5 phút |

05–07 dùng chung renderer 2D, khác nhau cách viết và đạo diễn. Không phải 7 engine riêng.

![Bảy dạng — khung hình kiểm thử](animation-video-studio/demos/comparison-v1.1.jpg)

## Dùng với Dot
1. Tải ZIP và gửi vào chat của Dot.
2. Yêu cầu đọc SKILL.md, giải nén trên máy dựng, thử mode phù hợp.
3. Đưa chủ đề, chọn phong cách và giọng có quyền sử dụng.

**Prompt mẫu:** "Hãy đọc bộ skill Animation Video Studio trong ZIP. Dựng video MP4 hoàn chỉnh theo chủ đề và mode tôi chọn, có giọng phù hợp, hoạt hình, hiệu ứng âm thanh khớp hành động, kiểm tra chất lượng trước khi gửi."

## Nâng cấp v1.1
- Thêm ba recipe storytelling, rig nhân vật đa tư thế, storyboard generic, renderer 2D theo từng shot, demo câm.
- Tối ưu đồng bộ lời thoại nhiều nhân vật, silent action, cache theo fingerprint, camera subpixel, giữ kích thước và phụ kiện, Foley nối cảnh và mixer.
- Cập nhật QC tư thế nằm, nét mặt, âm báo thức và nhịp phản ứng. Không đóng gói giọng clone/voice sample hay meme chưa xác minh quyền.

## Tài liệu học tập
- [Playbook kịch bản drama MXH v1.0](docs/drama-script-playbook.md): nghiên cứu storytelling, hook, xung đột, manh mối, cú lật, kịch bản 3–5 phút và đo hiệu quả; bổ trợ mode 07.
- [Thiết kế explainer bằng HTML, Canvas và Three.js](docs/explainer-video-patterns.md): recipe cắt lớp, hình ảnh vật lý, camera, GLB và kiểm tra va chạm bố cục; nghiên cứu từ doorlessai/explainer-video.
- Tài liệu cập nhật trực tuyến trên GitHub; ZIP phát hành v1.1 không đổi.

## Mã nguồn & phiên bản
- [SKILL.md](animation-video-studio/SKILL.md) | [Mã nguồn sửa trực tiếp](animation-video-studio/) | [Kết quả kiểm thử](animation-video-studio/demos/TEST-RESULTS.md)
- [Lịch sử cập nhật / Changelog](CHANGELOG.md) | [Commit history](https://github.com/tranlehai1992/animation-video-studio/commits/main/) | [Báo lỗi / góp ý](https://github.com/tranlehai1992/animation-video-studio/issues)
- Thư mục nguồn là bản duy trì chính; nhánh main chỉ giữ ZIP phiên bản mới nhất. Phiên bản cũ có thể truy cập từ lịch sử commit của GitHub.
- Khi nâng cấp, sửa từng file, chạy smoke và kiểm thử, đóng gói bằng package_release.py và thay ZIP phân phối cũ bằng bản mới.
- Các clip mẫu không có lời đọc; chất lượng thực tế phụ thuộc chủ đề, máy và tool. ZIP không tự động cài skill, không chứa model weights hay khóa API.
