# Records docs/demo.gif with VHS (https://github.com/charmbracelet/vhs): vhs demo.tape
# Needs the API key in .env; it is loaded off-screen and never shown.

Output docs/demo.gif

Set Shell "zsh"
Set FontSize 16
Set Width 1300
Set Height 600
Set Padding 24
Set TypingSpeed 40ms

Hide
Type "set -a; source .env; set +a; source .venv/bin/activate; PS1='$ '; clear"
Enter
Show

Type "python demo.py"
Sleep 500ms
Enter
# Wait until the prompt is back, then hold the last frame.
Wait@60s /^\$$/
Sleep 4s
