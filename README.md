# agent-workflow-setup

Bộ cài luồng làm việc cho coding agent (Claude Code, Antigravity…): doc đi kèm từng file code, HANDOFF theo nhánh, memory gọn, hook kiểm tra, định tuyến skill / MCP / plugin theo dự án để tiết kiệm token mà vẫn gọi đúng công cụ khi cần.

## Cài trên máy mới
1. Clone repo này (hoặc tải zip) về máy.
2. Mở Claude Code, gõ: `Đọc <thư mục repo>/START_HERE.md rồi làm theo, từng bước.`
3. Agent tự chép hook, script, skill, bảng định tuyến, memory, quy tắc CLAUDE.md (gộp, có sao lưu), đăng ký hook, thêm git ignore toàn máy, tắt plugin và chuyển MCP sẵn có vào kho riêng trên máy đó.
4. Việc anh tự làm khi agent hỏi: đồng ý tắt plugin/MCP; gõ `/plugin` tắt các plugin đồng bộ không dùng; connector và skill trên claude.ai áp dụng cả tài khoản nên chỉ cần tắt một lần.
5. Agent chạy `first_run.py` thử trước, anh OK thì mới `--write` dựng khung README cho các repo (kiểm tra `git status` trước/sau).
6. Kiểm tra: phiên mới gõ `/context`; vào một repo, hook sẽ đề xuất plugin/MCP cho repo đó một lần.

## Trong repo
| Đường dẫn | Nội dung |
|---|---|
| START_HERE.md | Điểm vào cho agent |
| SETUP_AGENT_WORKFLOW.md | Hướng dẫn từng bước + toàn bộ nội dung file (phụ lục) |
| files/agent-rules/ | DOCS_FLOW.md (quy tắc doc), TOOLS_FLOW.md (plugin/MCP theo dự án), readdoc.py, scaffold_docs.py, first_run.py |
| files/.claude/hooks/ | Hook Claude Code + doc của từng hook |
| files/.claude/skill_routes.json | Bảng định tuyến skill / công cụ |
| files/.claude/skills/ | Skill dùng chung |
| files/.gemini/GEMINI.md | Quy tắc cho Antigravity |
| files/memory/ | Memory quy tắc chung + dòng index |
| files/CLAUDE.append.md | Các mục thêm vào CLAUDE.md |

## An toàn
Không chứa token, mật khẩu, email hay thông tin công ty. Kho MCP (`mcp_catalog.json`, có token) không bao giờ được đóng gói: mỗi máy tự tạo.

## Cập nhật repo (trên máy chính)
`python agent-rules/build_setup_bundle.py --repo <thư mục repo>` → xem `git diff` → commit → push.
