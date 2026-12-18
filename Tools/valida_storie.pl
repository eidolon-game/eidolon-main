use strict; my %ok = map {$_=>1} qw(fase flag togli monete materiale affinita rep onore gola voce messaggio oggetto crimine parte muore luogo comparsa prezzi dopo timer rimanda fine duello furtivo pedina orme segno nascondi_piano nascondi salva_persona folla scena fuoco corteo carro suono rovina segui variante dimentica indizio_piano);
my %ar=(fase=>1,flag=>1,togli=>1,monete=>1,materiale=>2,affinita=>2,rep=>2,onore=>1,gola=>1,voce=>1,messaggio=>1,oggetto=>1,crimine=>2,parte=>1,muore=>1,luogo=>2,comparsa=>2,prezzi=>2,dopo=>2,timer=>2,rimanda=>0,fine=>1,duello=>2,furtivo=>2,pedina=>3,orme=>2,segno=>2,nascondi_piano=>2);
my ($st,$ph,%fasi,%com,@dlg,$nodes,@tg,$n,%id,$linea); my $err=0;
sub e{ print "$linea [$st] @_\n"; $err++ }
sub az{ my($a)=@_; my @t; my $c="";my $q=0; for my $ch(split //,$a){ if($ch eq '"'){$q^=1;next} if($ch eq ' '&&!$q){push @t,$c if length $c;$c="";next}$c.=$ch} push @t,$c if length $c; e("virgolette dispari: $a") if $q;
 for(my $i=0;$i<@t;$i++){my $k=$t[$i]; if(!$ok{$k}){ e("azione sconosciuta '$k' in: ".substr($a,0,90)); next} 
  if($k eq 'nascondi'){$i+= ($t[$i+2]//'') eq 'vicino'?3:1} elsif($k eq 'folla'){$i+=3} elsif(defined $ar{$k}){$i+=$ar{$k}} elsif($k =~ /^(scena|fuoco|corteo|carro|suono|rovina|segui|variante|dimentica|indizio_piano|salva_persona)$/){last}
  push @{$fasi{$st}{usa}},[$t[$i],$linea] if $k eq 'fase'; } }
sub chiudi{ for(@tg){ my($l,$x)=@$_; unless($nodes->{$x}){ $linea=$l; e("scelta verso la battuta $x che non esiste") } } @tg=(); $nodes={} }
while(<STDIN>){ $linea=$.; s/\r?\n//; my $T=$_; $T=~s/^\s+|\s+$//g; next if $T eq ''||$T=~/^#/;
 if($T=~/^\@(storia|evento)\s+([^|]+)/){chiudi();$st=$2;$st=~s/\s+$//; e("id ripetuto $st") if $id{$st}++; $ph=0; $fasi{$st}{def}{1}=1 if $1 eq 'evento'; next}
 if($T=~/^\@battute/){chiudi();$st='';next} next unless $st;
 if($T=~/^\@fase\s+(\d+)/){chiudi();$fasi{$st}{def}{$1}=1;next}
 if($T=~/^comparsa\s+(\S+)/&&$T=~/\|/){$com{$st}{$1}=1;next}
 if($T=~/^dialogo\s+(\S+)/){chiudi();next}
 if($T=~/^quando\s+([^{]*)\{(.*)$/){my $a=$2;$a=~s/\}//g;az($a);next}
 if($T=~/^- (.*)$/){my $r=$1;my $a=''; if($r=~s/\{(.*)$//){$a=$1;$a=~s/\}//g;az($a)} if($r=~/->\s*(\d+)\s*$/){push @tg,[$linea,$1]} elsif($r=~/->\s*(\S+)/ && $1!~/^fine/){e("destinazione strana $1")} my $x=$r;$x=~s/^\[[^\]]*\]\s*//;$x=~s/->.*//; e("scelta senza testo") if $x=~/^\s*$/; next}
 if($T=~/^(\d+)\./){$nodes->{$1}=1;next} }
chiudi(); for my $s(keys %fasi){for(@{$fasi{$s}{usa}||[]}){my($x,$l)=@$_; if($x ne '0'&&!$fasi{$s}{def}{$x}){print "$l [$s] fase $x inesistente\n";$err++}}}
print "ERRORI $err\n";
