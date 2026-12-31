# Animation Video Studio · 7 dạng sản xuất video
Version 1.1; portable skill, Vietnamese guide.

7 dạng / 4 renderer:
01 2D giải thích; 02 2.5D ghép lớp; 03 2.5D Blender tích hợp; 04 Three.js/WebGL 3D;
05 sitcom hài 2D; 06 POV cảm xúc 2D; 07 POV drama 2D. 05–07 là workflow kể chuyện trên cùng 2D engine, không phải 3 engine độc lập.

Cách dùng với Dot: gửi ZIP này và nhờ đọc SKILL.md, giải nén trên máy dựng, thử đúng mode. Đưa chủ đề, phong cách và giọng được phép sử dụng. Skill không tự động cài vào mọi Dot, không cấp phần mềm, máy tính hay tài khoản; phụ thuộc khả năng môi trường. Đối với Codex hỗ trợ folder skill, cài folder animation-video-studio bằng cơ chế được môi trường hỗ trợ.

Entry point SKILL.md; references/ hướng dẫn từng mode; scripts/ công cụ dựng, sync narration, mix Foley và QC; assets/ rig generic, code scene gốc, production references. Demos/ là các mẫu câm kỹ thuật, không đại diện độ hoàn thiện hoặc audio của tập mới.

Không đóng gói giọng đọc, weights, mẫu clone, giọng/thư viện riêng của người dùng, meme recordings, logo cá nhân hay thông tin tài khoản. Font Inter kèm OFL. Dependency tải riêng, tuân thủ giấy phép. Có source cho âm phi nhạc tự tạo và mixer; phát hành với asset có quyền sử dụng phù hợp.

## Chạy thử
Cần Python/Pillow/NumPy/SciPy, FFmpeg/ffprobe; Blender cho 02/03, Node + npm ci trong assets/webgl cho 04.
    python3 scripts/smoke.py --mode 05 --out work/smoke-05 --frames 30
Chọn mode 01–07. Khi sản xuất bản thật, dựng toàn bộ timeline có lời thoại/âm thanh đã kiểm tra. Các mode 05–07 dùng scripts/render_narrative.py và storyboard schema (references/narrative2d.md).
