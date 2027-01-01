# 命令の漏れを調べる：EVK（イベントで選べる命令）のうち、execCmd にも EV_ONLY にも無いものは、NPCの会話で読み飛ばされる
import re,sys,pathlib
s=(pathlib.Path(__file__).parent.parent/'src/template.html').read_text(encoding='utf-8')
def line(h):return s[s.index(h):].split('\n')[0]
ex=s[s.index('function execCmd(p,next)'):];ex=ex[:ex.index('\nfunction ',10)]
evk=set(re.findall(r"(\w+):'",line('const EVK={')))
done=set(re.findall(r"p\.kind===?'(\w+)'",ex))|set(re.findall(r"'(\w+)'",line('const EV_ONLY=').split(']')[0]))|{'msg'}
bad=sorted(evk-done);print('漏れ：',bad or 'なし');sys.exit(1 if bad else 0)
