# Animation Video Studio v1.0

Bộ skill dựng video hoạt hình từ một chủ đề cho Dot và các trợ lý AI có môi trường thực thi.

**[⬇ Tải toàn bộ skill v1.0 (ZIP)](./Animation-Video-Studio-v1.0.zip)**

## 4 phong cách

| Mã | Phong cách | Phù hợp |
|---|---|---|
| 01 | Hoạt hình 2D minh họa | Kiến thức đời sống, sơ đồ đơn giản |
| 02 | Hoạt hình 2.5D ghép lớp | Bối cảnh 3D và nhân vật 2D |
| 03 | Hoạt hình 2.5D Blender tích hợp | Cơ chế, máy móc, mô hình cắt lớp |
| 04 | Hoạt hình 3D bằng code (Three.js/WebGL) | Kể chuyện, nhân vật diễn xuất, góc máy linh hoạt |

![Bốn phong cách — khung hình kiểm thử](comparison.jpg)

## Cách dùng với Dot

1. Tải ZIP và gửi vào cuộc trò chuyện với Dot.
2. Yêu cầu Dot đọc `SKILL.md`, giải nén trên máy dựng và chạy thử renderer phù hợp.
3. Đưa chủ đề và chọn phong cách.

**Prompt mẫu:**

> Hãy đọc bộ skill Animation Video Studio trong file ZIP. Dùng nó để dựng video MP4 hoàn chỉnh về chủ đề tôi cung cấp, có lời đọc tiếng Việt, ví dụ minh họa, hình ảnh chuyển động và kiểm tra chất lượng.

## Mã nguồn và phiên bản

- [Xem SKILL.md](animation-video-studio/SKILL.md) và [toàn bộ mã nguồn](animation-video-studio/).
- Thư mục `animation-video-studio/` là bản nguồn cần chỉnh sửa và theo dõi bằng Git.
- ZIP v1.0 là bản phân phối cố định, để thuận tiện tải về và gửi cho Dot.
- Khi nâng cấp: chỉnh sửa mã nguồn, kiểm thử rồi đóng gói ZIP phiên bản mới.

## Bên trong ZIP

- `SKILL.md` điều phối bốn phong cách.
- `references/` hướng dẫn kịch bản, hình ảnh, âm thanh, dựng và QC.
- `scripts/` mã thực thi, dựng, đồng bộ narration và xuất MP4.
- `assets/` rig nhân vật, cảnh Three.js, mã tham khảo Blender 2.5D.
- `demos/` bốn clip kiểm thử (không lời đọc) và kết quả kiểm tra.

Cả bốn renderer đã được chạy thử xuất MP4 trong môi trường Linux cloud. Chất lượng và thời gian dựng thực tế phụ thuộc vào tài nguyên, công cụ và khả năng của trợ lý. ZIP không tự cài skill và không chứa bộ giọng clone, tài khoản, khóa API hoặc model weights. Các dependency được tải riêng và tuân thủ giấy phép của chúng.
