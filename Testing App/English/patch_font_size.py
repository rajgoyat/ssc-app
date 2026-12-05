"""
Vocab Alert - font size patch
Run:  python patch_font_size.py
Folder: jahan index.html rakhi hai (English folder).
Backup: index_backup_before_font.html
Dobara run karoge to kuch double nahi hoga.
"""
import os, shutil, sys

FILE = "index.html"
BACKUP = "index_backup_before_font.html"
MARK = "/* ===== BIGGER FONTS PATCH ===== */"

CSS = MARK + """
/* Chhote text ko thoda bada kiya. Aur bada chahiye to numbers badha do. */
.brand{font-size:22px}
.server-state{font-size:11px}
.clock{font-size:16px}
.normal-timer-setting,.round-setting,.hindi-delay-box{font-size:11px}
.normal-timer-setting input,.normal-timer-setting select,.round-setting input,.hindi-delay-box input,.auto-play-control input{font-size:12px}
.content-btn{font-size:12px}
.editcur-btn{font-size:11px}
.section-toggle-btn{font-size:11px}
#wnum{font-size:13px}
.topsearch-input,.qno-input{font-size:12px}
.label{font-size:11px}
.val{font-size:18px}
.pill{font-size:13px}
.count{font-size:13px}
.pool-btn,.pool-count{font-size:11px}
.auto-play-label,.auto-play-unit,.auto-play-countdown,.auto-play-btn{font-size:11px}
.cat-multi summary{font-size:12px}
.cat-opt{font-size:13px}
.cat-opt small,.cat-hint{font-size:11px}
.main-card-next-btn,.main-card-prev-btn{font-size:15px}
.managetop-title{font-size:12px}
.manage-action-btn{font-size:11px}
.action-menu-item,.action-menu-close{font-size:12px}
.searchwrap input{font-size:15px}
.searchitem .si-en{font-size:15px}
.searchitem .si-hi{font-size:13px}
.searchitem .si-meaning,.searchitem .si-sentence{font-size:13px}
.searchitem .si-extra{font-size:11px}
.searchempty,.missinghint{font-size:13px}
.savemissing-btn{font-size:12px}
.edittitle{font-size:20px}
.field label{font-size:11px}
.field input,.field textarea{font-size:15px}
.addbtn,.cancelbtn,.deletebtn{font-size:11px}
.addmsg,.tool-msg{font-size:12px}
.tool-panel-title{font-size:14px}
.type-choice-btn{font-size:11px}
.question-format-btn{font-size:10px}
.array-help{font-size:12px}
.array-textarea{font-size:13px}
.small-tool-btn{font-size:11px}
.missing-section-title{font-size:12px}
.missing-text{font-size:14px}
.missing-empty{font-size:12px}
/* MCQ test studio */
.mcq-studio-kicker{font-size:11px}
.mcq-studio-title{font-size:26px}
.mcq-studio-subtitle{font-size:13px}
.mcq-step-no{font-size:11px}
.mcq-step-title{font-size:14px}
.mcq-step-note{font-size:11px}
.mcq-pool-choice b{font-size:13px}
.mcq-pool-choice small{font-size:10px}
.mcq-category-name{font-size:11px}
.mcq-chip-count{font-size:10px!important}
.mcq-category-mini{font-size:9.5px}
.mcq-setting-label{font-size:10px}
.mcq-order-btn,.mcq-setting-card .mcq-order-btn{font-size:11px}
.mcq-number-input,.mcq-question-count-wrap .mcq-number-input{font-size:13px}
.mcq-question-count-wrap .mcq-available-count{font-size:11px}
.mcq-start-modern{font-size:13px}
.mcq-home-state b{font-size:12px}
.mcq-home-state span{font-size:11px}
.mcq-run-title-wrap strong{font-size:19px}
.mcq-run-eyebrow{font-size:10px}
.mcq-stat-pill{font-size:10px}
.mcq-tag{font-size:9.5px}
.mcq-group-context{font-size:11px}
.mcq-part-kicker{font-size:11px}
.mcq-part-pool{font-size:10px}
.mcq-part-question{font-size:18px}
.mcq-question-card-modern .mcq-question-text{font-size:19px}
.mcq-question-card-modern .mcq-option{font-size:15px}
.mcq-option-letter,.mcq-question-card-modern .mcq-option-letter{font-size:11px}
.mcq-feedback,.mcq-question-card-modern .mcq-feedback{font-size:13px}
.mcq-action-btn{font-size:11px}
.mcq-nav-dot{font-size:10px}
.mcq-result-copy p{font-size:12px}
.mcq-result-stat small{font-size:9.5px}
.mcq-review-q{font-size:14px}
.mcq-review-a{font-size:12px}
.mcq-review-exp{font-size:13px}
.mcq-empty{font-size:13px}
/* Question manager */
.question-manager-subtitle{font-size:11px}
.answer-filter-field>span{font-size:10px}
.answer-search-input,.answer-category-select{font-size:13px}
.answer-bank-summary{font-size:11px}
.answer-bank-q{font-size:15px}
.answer-chip{font-size:10px}
.answer-bank-parent{font-size:11px}
.answer-bank-correct{font-size:13px}
.answer-bank-exp{font-size:13px}
.question-editor-title{font-size:17px}
.question-editor-field label{font-size:11px}
.question-editor-field input,.question-editor-field textarea,.question-editor-field select{font-size:15px}
/* Hard + dialogs */
.hard-pop,.hard-pop-act,.hard-chip{font-size:12px}
.hard-pop-title{font-size:13px}
.hard-pop-sub,.hard-pop-label{font-size:11px}
.move-choice-title{font-size:17px}
.move-choice-text{font-size:14px}
@media(max-width:640px){
  .word-en{font-size:38px}
  .val{font-size:16px}
  .mcq-question-card-modern .mcq-question-text,.mcq-part-question{font-size:17px}
  .mcq-question-card-modern .mcq-option{font-size:14px}
}
"""

def main():
    if not os.path.exists(FILE):
        print("ERROR: %s is folder me nahi mili. Script ko index.html wale folder me chalao." % FILE)
        sys.exit(1)
    with open(FILE, "r", encoding="utf-8") as f:
        html = f.read()
    if MARK in html:
        print("Font patch pehle se laga hua hai. Kuch nahi badla.")
        return
    idx = html.rfind("</head>")
    if idx == -1:
        print("ERROR: </head> nahi mila.")
        sys.exit(1)
    shutil.copyfile(FILE, BACKUP)
    new_html = html[:idx] + "<style>\n" + CSS + "</style>\n" + html[idx:]
    with open(FILE, "w", encoding="utf-8") as f:
        f.write(new_html)
    print("Done. Backup:", BACKUP)
    print("Browser me Ctrl+F5 dabao.")

main()
