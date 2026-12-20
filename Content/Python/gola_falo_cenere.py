"""Una sola sezione per le lingue di fuoco, le braci e le faville del falò."""
from pathlib import Path
import runpy

NAME = "M_GolaFaloCenere"

# Dati.x da zero a uno per le fiamme, da 1,2 a 1,9 per le braci e
# da 2,1 a 2,9 per le faville. La seconda coordinata sfasa il movimento.
FAVILLA = r"""
float seme = frac(Dati.y);
float g = seme * 6.28318530718;
float eta = frac(Tempo * (0.61 + 0.44 * seme) + 2.71 * seme);
"""

MOVIMENTO = FAVILLA + r"""
if (Dati.x >= 2.0) {
    float z = eta * (75.0 + 26.0 * sin(g*4.0));
    return float3(eta * (14.3 + 9.0 * cos(g+eta*4.2)), 9.7 * eta * sin(g*2.0+eta*6.), z);
}
if (Dati.x > 1.05) return float3(0.,0.,0.);
float t = saturate(Dati.x);
float onda = (t*t) * (3.-2.*t);
float su = 5.9*sin(Tempo*7.9+g*1.6)+3.6*sin(Tempo*13.9-g)+2.4*sin(Tempo*3.1+g);
float x = 5.4+4.9*sin(Tempo*4.45-3.1*t)+2.1*sin(Tempo*12.61-t*4.19+g);
float y = 2.9*cos(Tempo*7.04-4.1*t+g)+2.5*sin(Tempo*5.36-t*6.8+3.*g);
return float3(x,y,su) * onda;
"""

LUCE = FAVILLA + r"""
if (Dati.x >= 2.0)
    return lerp(float3(5.2,2.52,.62),float3(1.37,.17,.011),eta);
if (Dati.x > 1.05) {
    float calor = .43+.27*sin(Tempo*1.98+g)+.23*sin(Tempo*3.71-g*1.5);
    return lerp(float3(.29,.012,.002),float3(2.82,.361,.019),saturate(calor)*saturate(Dati.x-.84));
}
float t = saturate(Dati.x);
float3 rosso = float3(1.37,.139,.014);
float3 oro = float3(4.09,1.22,.117);
float3 sale = float3(5.89,3.83,1.02);
float3 tinta = lerp(rosso,sale,smoothstep(.02,.29,t));
tinta = lerp(tinta,oro,smoothstep(.29,.66,t));
tinta = lerp(tinta,rosso,smoothstep(.66,1.,t));
return tinta * (.91+.14*sin(Tempo*7.9+g*1.6)+.09*sin(Tempo*13.9-g));
"""

VISIBILE = FAVILLA + r"""
float lontano = 1.-smoothstep(4800.,5530.,Distanza);
if (Dati.x < 2.) return lontano;
float vita = smoothstep(.032,.19,eta)*(1.-smoothstep(.59,.87,eta));
return vita*lontano;
"""


def prepare():
    base = Path(__file__).with_name("gola_ceri_cenere.py")
    make = runpy.run_path(str(base))["costruisci"]
    return make(NAME, "FALO", LUCE, MOVIMENTO, VISIBILE, maschera_mobile=True)


if __name__=="__main__":
    prepare()
