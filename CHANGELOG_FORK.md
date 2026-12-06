# Changelog bản fork TaoF

## 2026-12-06 — Nâng cấp nền tảng (fork)
- Thêm bộ test tự động (silence trim, SRT, SRT QC, API key) + CI GitHub Actions
  chạy trên Ubuntu/Windows, Python 3.11/3.12.
- Thêm workflow build Windows: bấm chạy tay hoặc đẩy tag `v*` để tự build
  `VideoAI-win64.zip` và đăng Release, không cần máy Windows cá nhân.
- Ghim khoảng phiên bản trong requirements.txt để tránh thư viện mới phá tool.
- Key Gemini đọc thêm từ biến môi trường `GEMINI_API_KEYS` (không ghi xuống đĩa);
  file api_keys.json được đặt quyền 0600 ở nơi hệ điều hành hỗ trợ.
- Thêm kiểm tra chất lượng SRT: `python -m gemini_full_video_editor.srt_qc file.srt`
  báo cue chồng nhau, đọc quá nhanh, dòng quá dài, cue quá ngắn/dài.
- Thêm SECURITY.md ghi rõ rủi ro lưu key/token dạng thường.
- Ghi công tác giả gốc giữ nguyên; repo gốc không có LICENSE.
- Giao diện mới kiểu MusicBar: nền tối/sáng chuyển đổi được (nút ☀/☾ ở launcher,
  lựa chọn được nhớ, áp dụng cho mọi tool), thẻ tool dạng lưới có icon + tìm kiếm,
  logo equalizer mint-tím, nút/tab/bảng theo cùng một hệ màu.
- Xoá `copy.py` (bản cũ trùng tool TTS): tên file che khuất module `copy` chuẩn
  của Python, làm `py -m venv` chạy trong thư mục repo vỡ vòng import trên
  Python 3.14. Đây là lỗi thật gặp khi cài trên máy Windows.
- Bỏ model gemini-2.5-* khỏi danh sách mặc định: key mới bị Google trả 404
  "no longer available to new users"; mặc định chuyển sang gemini-3.5-flash-lite
  đúng model Google khuyến nghị trong thông báo lỗi.
