"""Creative ANSI Colour Gradient Studio."""
import argparse
from dataclasses import dataclass

def print_header(title):
    """Print a clear section header."""
    line = "=" * max(40, len(title) + 4)
    print(line); print(f"  {title}"); print(line)

def format_table(headers, rows):
    """Return an aligned plain-text table."""
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    def fmt(row):
        return " | ".join(str(c).ljust(widths[i]) for i, c in enumerate(row))
    sep = "-+-".join("-" * w for w in widths)
    return "\n".join([fmt(headers), sep] + [fmt(r) for r in rows])

def bar(value, maximum, width=24):
    """Return a text progress bar."""
    if maximum <= 0:
        return "[" + "-" * width + "]"
    filled = int(round(width * min(value, maximum) / maximum))
    return "[" + "#" * filled + "-" * (width - filled) + "]"

def clamp(value, low, high):
    return max(low, min(high, value))

def mean(values):
    return sum(values)/len(values) if values else 0.0

def median(values):
    if not values: return 0.0
    s=sorted(values); n=len(s)
    return s[n//2] if n%2 else (s[n//2-1]+s[n//2])/2

def percentage(part, whole):
    return round(100*part/whole,1) if whole else 0.0

def chunked(items, size):
    """Yield successive chunks of a sequence."""
    for i in range(0, len(items), size):
        yield items[i:i+size]

def dedupe(items):
    """Remove duplicates while preserving order."""
    seen=set(); out=[]
    for item in items:
        if item not in seen:
            seen.add(item); out.append(item)
    return out

def word_wrap(text, width=72):
    """Wrap text to a maximum width without breaking words."""
    lines=[]; current=""
    for word in text.split():
        if len(current)+len(word)+1>width and current:
            lines.append(current); current=word
        else:
            current=(current+" "+word).strip()
    if current: lines.append(current)
    return lines

def pluralise(count, singular, plural=None):
    return singular if count==1 else (plural or singular+"s")

def safe_divide(a, b, default=0.0):
    return a/b if b else default

def summarise_numbers(values):
    """Return count/min/max/mean/median for a numeric list."""
    if not values: return {"count":0}
    return {"count":len(values),"min":min(values),"max":max(values),
            "mean":round(mean(values),2),"median":median(values)}

@dataclass
class Colour:
    r:int; g:int; b:int
    @classmethod
    def from_hex(cls,text):
        t=text.lstrip("#"); return cls(int(t[0:2],16),int(t[2:4],16),int(t[4:6],16))
    def to_hex(self): return f"#{self.r:02X}{self.g:02X}{self.b:02X}"
    def ansi_fg(self): return f"\033[38;2;{self.r};{self.g};{self.b}m"
    def ansi_bg(self): return f"\033[48;2;{self.r};{self.g};{self.b}m"
    def luminance(self): return round(0.2126*self.r+0.7152*self.g+0.0722*self.b,1)

RESET="\033[0m"
PALETTES={"sunset":["#2B1055","#7597DE","#FF7E5F","#FEB47B"],"ocean":["#0F2027","#203A43","#2C5364","#00C9FF"],
 "forest":["#0B3D2E","#14532D","#22C55E","#BBF7D0"],"neon":["#FF00E5","#7C00FF","#00E5FF","#00FF87"],
 "shin-orange":["#7C2D12","#EA580C","#F97316","#FDBA74"]}

def lerp(a,b,t): return Colour(*(round(getattr(a,c)+(getattr(b,c)-getattr(a,c))*t) for c in "rgb"))

def gradient(stops,steps):
    colours=[Colour.from_hex(s) for s in stops]; out=[]
    if steps==1: return [colours[0]]
    for i in range(steps):
        pos=i/(steps-1)*(len(colours)-1); idx=min(int(pos),len(colours)-2)
        out.append(lerp(colours[idx],colours[idx+1],pos-idx))
    return out

def gradient_text(text,stops):
    cols=gradient(stops,max(len(text),1))
    return "".join(c.ansi_fg()+ch for c,ch in zip(cols,text))+RESET

def gradient_bar(stops,width=48):
    return "".join(c.ansi_bg()+" "+RESET for c in gradient(stops,width))

def complementary(colour):
    return Colour(255-colour.r,255-colour.g,255-colour.b)


# --- Reporting helpers ---------------------------------------------------
def to_markdown_table(headers, rows):
    """Render rows as a GitHub-flavoured Markdown table."""
    head = "| " + " | ".join(str(h) for h in headers) + " |"
    sep = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join([head, sep] + body)

def bullet_list(items, marker="-"):
    """Return items as a simple bullet list."""
    return "\n".join(f"{marker} {item}" for item in items)

def numbered_list(items):
    """Return items as a numbered list."""
    return "\n".join(f"{i}. {item}" for i, item in enumerate(items, 1))

def truncate(text, width=60, suffix="..."):
    """Shorten text to width characters, adding a suffix if cut."""
    text = str(text)
    if len(text) <= width:
        return text
    return text[: max(0, width - len(suffix))].rstrip() + suffix

def rating_label(score, maximum=100):
    """Convert a numeric score into a short quality label."""
    pct = percentage(score, maximum)
    if pct >= 90:
        return "excellent"
    if pct >= 75:
        return "good"
    if pct >= 55:
        return "fair"
    return "needs work"

def demo():
    print_header("Creative ANSI Colour Gradient Studio")
    for name,stops in PALETTES.items():
        print(f"\n{name}: {' -> '.join(stops)}")
        print(gradient_bar(stops))
        print(gradient_text("Shin Craft Motion - Shabd Vyas",stops))
        cols=gradient(stops,5)
        print(" stops:",", ".join(c.to_hex() for c in cols))
    c=Colour.from_hex("#F97316")
    print(f"\nOrange {c.to_hex()} luminance={c.luminance()} complement={complementary(c).to_hex()}")
    rows=[[n,len(s),gradient(s,9)[4].to_hex()] for n,s in PALETTES.items()]
    print("\n"+format_table(["Palette","Stops","Mid colour"],rows))
def main():
    p=argparse.ArgumentParser(); p.add_argument("--palette",default=None); a=p.parse_args()
    if a.palette in PALETTES: print(gradient_bar(PALETTES[a.palette])); print(gradient_text(a.palette,PALETTES[a.palette]))
    else: demo()
if __name__=="__main__": main()
