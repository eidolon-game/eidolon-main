#!/usr/bin/perl
# (25 nov) VALIDATORE DELLE STANZE DEL DUNGEON A SEZIONI (Content_Raw/Dati/sezioni_*.txt, catalogo_*.txt, mano_*.txt).
# Uso:  perl Tools/valida_stanze.pl [-v] <file> [<file>...]        (-v stampa anche la pianta delle stanze con errori)
# Stampa una riga per stanza: OK oppure ERRORE col motivo; gli AVVISI stanno in coda alla stessa riga. In fondo il totale.
# Esce con 1 se c e almeno un errore.
#
# Le regole seguono quello che il gioco fa DAVVERO (Source/LaGola/GolaSezioni.cpp):
#   - GszLeggi: una riga della pianta con uno spazio dentro viene SALTATA; servono 20 righe da 20 caratteri; una riga vuota chiude la stanza;
#   - GszPieno: sono roccia  # o V  (e per gli altri biomi  l N O Z u X Q I W); tutto il resto e pavimento;
#   - GszPorte: su un lato c e una porta se una delle caselle 8-11 del bordo non e roccia (l intestazione non viene letta: conta il disegno);
#   - arredi con collisione: T forziere, B sarcofago, L candelabro, A altare, S statua (GolaStanzeArreda), C colonna di sale (un masso per
#     gruppo), * albero di sale; ~ diventa un disco di salamoia per ogni gruppo di caselle vicine (si passa); gli altri simboli sono pavimento;
#   - Scava/Dentro: se serve, il gioco apre un varco largo 2 dal centro di un lato SENZA porta e scava verso l interno finche trova pavimento.
#
# ERRORI (rompono la stanza nel gioco, valgono per ogni file):
#   griglia non 20x20, spazi nelle righe, intestazione rotta, ruolo sconosciuto, porte dichiarate che non corrispondono ai varchi sul bordo
#   (stretta d = caselle 9-10, larga D = caselle 8-11, nessun altro varco), pavimento non raggiungibile da ogni porta (gli arredi contano
#   come ostacoli), arredo murato, arredo che tappa un passaggio largo una casella, nome ripetuto (anche negli altri file dello stesso bioma).
# AVVISI (regole di progetto per le stanze NUOVE; i cataloghi generati possono non rispettarle):
#   ruolo diverso da area, meno di 2 porte, fascia esterna di 2 caselle non neutra, M assenti/troppi o a meno di 5 caselle da una porta,
#   piu di un T, caselle calpestabili fuori da 90-240, nome non minuscolo, simbolo fuori dalla legenda, scavo d emergenza (lato senza
#   porta) che non trova pavimento o finisce contro un arredo. Sul file: T in piu di meta delle stanze, nessuna stanza con 3 o 4 porte.
use strict; use warnings; use utf8;
binmode(STDOUT, ':utf8'); binmode(STDERR, ':utf8');

my $L = 20;
my %PIENO = map { $_ => 1 } split //, '#oVlNOZuXQIW';          # GszPieno
my %OSTACOLO = map { $_ => 1 } split //, 'TBLASC*Y';            # arredi con collisione (pavimento per la mappa, ma non ci si passa)
my %LEGENDA_CRIPTE = map { $_ => 1 } split //, '#.,~oV=^dDTLASBCRMKEU*';
my %NOTI = (%LEGENDA_CRIPTE, map { $_ => 1 } split //, 'lNOZuXQIWYrfwgnPHbqciGFJxkavshyetzpj');
my %RUOLI = map { $_ => 1 } qw(accampamento area affaccio uscita);
my @LATI = qw(N E S O);
my ($MINC, $MAXC, $DISTM) = (90, 240, 5);

my $verboso = 0; my @file;
for (@ARGV) { if ($_ eq '-v') { $verboso = 1 } else { push @file, $_ } }
die "uso: perl Tools/valida_stanze.pl [-v] <file> [<file>...]\n" unless @file;

sub chiave { my $n = lc shift; $n =~ s/['\x{2019}`]/ /g; $n =~ s/\s+/ /g; $n =~ s/^ | $//g; return $n }

# legge un file: restituisce le stanze { nome, ruolo, porte, nota, righe, riga (numero dell intestazione) } e il numero di intermezzi
sub leggi {
  my ($fn) = @_; open my $f, '<:encoding(UTF-8)', $fn or die "non riesco ad aprire $fn: $!\n";
  my (@st, $cur); my $nint = 0; my $n = 0;
  my $chiudi = sub { push @st, $cur if $cur; $cur = undef };
  while (my $r = <$f>) { $n++; $r =~ s/[\r\n]+$//; $r =~ s/^\x{FEFF}//;
    if ($r =~ /^\@/) { $chiudi->();
      if ($r !~ /^\@sezione\b/) { $nint++; next }
      my @p = map { my $t = $_; $t =~ s/^\s+|\s+$//g; $t } split /\|/, substr($r, 8), -1;
      $cur = { nome => $p[0] // '', ruolo => $p[1] // '', porte => $p[2], nota => $p[3], righe => [], riga => $n }; next }
    next unless $cur;
    if ($r =~ /^\s*$/) { $chiudi->(); next }
    push @{ $cur->{righe} }, $r; }
  $chiudi->(); close $f; return (\@st, $nint);
}

# cella, con il fuori-griglia = roccia
sub cel { my ($g, $x, $y) = @_; return '#' if $x < 0 || $y < 0 || $x >= $L || $y >= $L; return $g->[$y][$x] }
sub pieno { return $PIENO{ $_[0] } ? 1 : 0 }
sub libero { my $c = $_[0]; return (!$PIENO{$c} && !$OSTACOLO{$c}) ? 1 : 0 }
# casella numero k (0-19) del bordo di un lato, e passo verso l interno
sub bordo { my ($lato, $k) = @_; return $lato eq 'N' ? ($k, 0) : $lato eq 'S' ? ($k, $L - 1) : $lato eq 'O' ? (0, $k) : ($L - 1, $k) }
sub dentro { my ($lato) = @_; return $lato eq 'N' ? (0, 1) : $lato eq 'S' ? (0, -1) : $lato eq 'O' ? (1, 0) : (-1, 0) }

sub valida {
  my ($s, $cripte) = @_; my (@e, @a); my %info = (calp => 0, m => 0, t => 0, porte => 0);
  push @e, 'nome mancante' if $s->{nome} eq '';
  push @a, 'nome non tutto minuscolo' if $s->{nome} ne lc $s->{nome};
  if (!$RUOLI{ $s->{ruolo} }) { push @e, "ruolo sconosciuto '$s->{ruolo}'" } elsif ($s->{ruolo} ne 'area') { push @a, "ruolo '$s->{ruolo}' (le stanze nuove sono 'area')" }
  push @e, 'intestazione senza le porte (serve: nome | ruolo | porte | nota)' unless defined $s->{porte};
  push @a, 'intestazione senza la nota con l idea' unless defined $s->{nota} && $s->{nota} ne '';
  my %dich;   # lato -> d o D
  for my $t (split ' ', ($s->{porte} // '')) {
    if ($t =~ /^([NESO])([dD])$/) { push @e, "porta $1 dichiarata due volte" if $dich{$1}; $dich{$1} = $2 } else { push @e, "porta scritta male '$t'" } }
  $info{porte} = scalar keys %dich;
  push @a, 'meno di 2 porte (vicolo cieco)' if $info{porte} < 2;
  # griglia
  my @r = @{ $s->{righe} }; my $rotta = 0;
  if (@r != $L) { push @e, 'la pianta ha ' . scalar(@r) . ' righe invece di 20'; $rotta = 1 }
  for my $i (0 .. $#r) { my $n = $i + 1;
    if ($r[$i] =~ /\s/) { push @e, "riga $n con spazi (il gioco la salta)"; $rotta = 1 }
    if (length($r[$i]) != $L) { push @e, "riga $n lunga " . length($r[$i]) . ' invece di 20'; $rotta = 1 } }
  return (\@e, \@a, \%info) if $rotta;
  my @g = map { [ split // ] } @r;
  my %sconosciuti; for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { my $c = $g[$y][$x]; $sconosciuti{$c} = 1 if !($cripte ? $LEGENDA_CRIPTE{$c} : $NOTI{$c}) } }
  push @a, 'simboli fuori dalla legenda' . ($cripte ? ' delle Cripte' : '') . ' (per il gioco sono pavimento): ' . join(' ', sort keys %sconosciuti) if %sconosciuti;
  # porte: i varchi del bordo devono essere esattamente quelli dichiarati
  my @celleporta;   # caselle di bordo delle porte dichiarate: [x, y, lato]
  for my $lato (@LATI) {
    my @ap = grep { my ($x, $y) = bordo($lato, $_); !pieno($g[$y][$x]) } 0 .. $L - 1;
    my $t = $dich{$lato};
    if (!$t) { push @e, "varco sul lato $lato (caselle @ap) senza porta dichiarata" if @ap; next }
    my @vuole = $t eq 'd' ? (9, 10) : (8 .. 11);
    push @e, "porta $lato$t: il varco deve stare nelle caselle @vuole del lato, invece e in: " . (@ap ? "@ap" : 'nessuna') if "@ap" ne "@vuole";
    for my $k (@vuole) { my ($x, $y) = bordo($lato, $k); push @celleporta, [$x, $y, $lato] if !pieno($g[$y][$x]) } }
  # fascia neutra di 2 caselle: solo roccia e il corridoio delle porte, di pavimento semplice
  { my %sporco;
    for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { next unless $x < 2 || $y < 2 || $x > $L - 3 || $y > $L - 3; my $c = $g[$y][$x]; next if $c eq '#';
      my $ok = 0;
      for my $lato (keys %dich) { my @vuole = $dich{$lato} eq 'd' ? (9, 10) : (8 .. 11);
        my ($k, $prof) = ($lato eq 'N') ? ($x, $y) : ($lato eq 'S') ? ($x, $L - 1 - $y) : ($lato eq 'O') ? ($y, $x) : ($y, $L - 1 - $x);
        $ok = 1 if $prof < 2 && grep { $_ == $k } @vuole; }
      if (!$ok) { $sporco{'fuori dal corridoio delle porte'}++ } elsif ($c !~ /^[.dD]$/) { $sporco{"con '$c' nel corridoio di una porta"}++ } } }
    push @a, 'fascia esterna non neutra: ' . join(', ', map { "$sporco{$_} caselle $_" } sort keys %sporco) if %sporco; }
  # raggiungibilita: dalle porte, passando solo sul pavimento libero (gli arredi con collisione sono ostacoli)
  my (@comp, @dim); my $ncomp = 0;
  for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { next if !libero($g[$y][$x]) || defined $comp[$y][$x];
    my @q = ([$x, $y]); $comp[$y][$x] = $ncomp; my $n = 0;
    while (@q) { my ($qa, $qb) = @{ shift @q }; $n++;
      for my $d ([1, 0], [-1, 0], [0, 1], [0, -1]) { my ($u, $w) = ($qa + $d->[0], $qb + $d->[1]);
        next if $u < 0 || $w < 0 || $u >= $L || $w >= $L || !libero($g[$w][$u]) || defined $comp[$w][$u]; $comp[$w][$u] = $ncomp; push @q, [$u, $w] } }
    $dim[$ncomp] = $n; $ncomp++ } }
  my $tot = 0; $tot += $_ for @dim; $info{calp} = $tot;
  my $princ; if (@celleporta) { my ($x, $y) = @{ $celleporta[0] }; $princ = $comp[$y][$x] } elsif (@dim) { ($princ) = sort { $dim[$b] <=> $dim[$a] } 0 .. $#dim }
  if (defined $princ) {
    my %latifuori; for my $p (@celleporta) { my $c = $comp[ $p->[1] ][ $p->[0] ]; $latifuori{ $p->[2] } = 1 if !defined $c || $c != $princ }
    push @e, 'porte non collegate tra loro (staccate dalla prima: ' . join(' ', sort keys %latifuori) . ')' if %latifuori;
    my $isolate = $tot - $dim[$princ];
    if ($isolate > 0) { my @dove; for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { push @dove, "($x,$y)" if defined $comp[$y][$x] && $comp[$y][$x] != $princ } }
      my $ult = $#dove > 5 ? 5 : $#dove; push @e, "$isolate caselle di pavimento non raggiungibili dalle porte: " . join(' ', @dove[0 .. $ult]) . ($#dove > 5 ? ' ...' : '') }
    # arredo murato: non tocca nessun pavimento libero, quindi non si raggiunge
    for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { my $c = $g[$y][$x]; next unless $c =~ /^[TBLAS]$/;
      my $tocca = 0; for my $d ([1, 0], [-1, 0], [0, 1], [0, -1]) { $tocca = 1 if libero(cel(\@g, $x + $d->[0], $y + $d->[1])) }
      push @e, "arredo '$c' in ($x,$y) murato: nessun pavimento libero accanto" unless $tocca } }
  } else { push @e, 'nessuna casella calpestabile' }
  # arredo che tappa un passaggio largo una casella: roccia su due lati opposti, pavimento sugli altri due
  for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { my $c = $g[$y][$x]; next unless $OSTACOLO{$c};
    my ($pn, $ps, $po, $pe) = (pieno(cel(\@g, $x, $y - 1)), pieno(cel(\@g, $x, $y + 1)), pieno(cel(\@g, $x - 1, $y)), pieno(cel(\@g, $x + 1, $y)));
    push @e, "l arredo '$c' in ($x,$y) tappa un passaggio largo una casella" if ($pn && $ps && !$po && !$pe) || ($po && $pe && !$pn && !$ps) } }
  # conteggi di progetto
  push @a, "$tot caselle calpestabili (devono essere tra $MINC e $MAXC)" if $tot < $MINC || $tot > $MAXC;
  my (@m, @t); for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { push @m, [$x, $y] if $g[$y][$x] eq 'M'; push @t, [$x, $y] if $g[$y][$x] eq 'T' } }
  $info{m} = scalar @m; $info{t} = scalar @t;
  push @a, 'nessun M (posto di un branco)' if !@m; push @a, scalar(@m) . ' M (al massimo 2)' if @m > 2;
  for my $q (@m) { my $min = 99; for my $p (@celleporta) { my $d = sqrt(($q->[0] - $p->[0]) ** 2 + ($q->[1] - $p->[1]) ** 2); $min = $d if $d < $min }
    push @a, sprintf('M in (%d,%d) a %.1f caselle dalla porta piu vicina (minimo %d)', $q->[0], $q->[1], $min, $DISTM) if $min < $DISTM }
  push @a, scalar(@t) . ' T (al massimo un forziere per stanza)' if @t > 1;
  # scavo d emergenza (Scava/Dentro): dal centro di un lato senza porta il gioco puo aprire un varco largo 2 e scavare finche trova pavimento
  for my $lato (@LATI) { next if $dich{$lato}; my ($dx, $dy) = dentro($lato); my ($x, $y) = bordo($lato, 9); my ($lx, $ly) = $dx ? (0, 1) : (1, 0); my $arr = -1; my %rotti;
    for my $p (0 .. 9) { my ($cx, $cy) = ($x + $dx * $p, $y + $dy * $p);
      if ($p > 1 && !pieno($g[$cy][$cx])) { $arr = $p; last }
      for my $q ([$cx, $cy], [$cx + $lx, $cy + $ly]) { my $c = $g[ $q->[1] ][ $q->[0] ]; $rotti{$c} = 1 if $c eq 'o' || $c eq 'V' } }
    if ($arr < 0) { push @a, "scavo d emergenza dal lato $lato: nessun pavimento entro 10 caselle sull asse (resterebbe un cunicolo cieco)"; next }
    push @a, "scavo d emergenza dal lato $lato: attraversa " . join(' e ', map { $_ eq 'o' ? 'una colonna' : 'il vuoto' } sort keys %rotti) if %rotti;
    my ($cx, $cy) = ($x + $dx * $arr, $y + $dy * $arr); my $c = $g[$cy][$cx]; my $c2 = $g[ $cy + $ly ][ $cx + $lx ];
    if ($OSTACOLO{$c} || $OSTACOLO{$c2}) { push @a, "scavo d emergenza dal lato $lato: finisce contro un arredo ('$c$c2' in ($cx,$cy))" }
    elsif (defined $princ && (!defined $comp[$cy][$cx] || $comp[$cy][$cx] != $princ)) { push @a, "scavo d emergenza dal lato $lato: arriva in una zona staccata dal resto" } }
  return (\@e, \@a, \%info);
}

my %visti; my ($nst, $nok, $nerr, $navv, $nstavv, $nint) = (0, 0, 0, 0, 0, 0);
my %dati;
for my $fn (@file) { my ($st, $ni) = leggi($fn); $dati{$fn} = $st; $nint += $ni; }
# nomi degli altri file dello stesso bioma (sezioni_/catalogo_/mano_) non passati sulla riga di comando: servono solo per i doppioni
my %altri;
for my $fn (@file) { next unless $fn =~ m{^(.*?)(sezioni|catalogo|mano)_(\w+)\.txt$}; my ($dir, $tipo, $bioma) = ($1, $2, $3);
  for my $t (qw(sezioni catalogo mano)) { my $fr = "$dir${t}_$bioma.txt"; next if $t eq $tipo || !-f $fr || (grep { $_ eq $fr } @file) || $altri{$fr}++;
    my ($st) = leggi($fr); for my $s (@$st) { my $k = chiave($s->{nome}); $visti{$k} = "${t}_$bioma.txt" unless defined $visti{$k} } } }
for my $fn (@file) { my $st = $dati{$fn}; (my $corto = $fn) =~ s{.*[/\\]}{}; my $cripte = $corto =~ /cripte/ ? 1 : 0; my ($cont, $conT, $con3, $errF) = (0, 0, 0, 0);
  for my $s (@$st) { my ($e, $a, $i) = valida($s, $cripte); my $k = chiave($s->{nome});
    if (defined $visti{$k}) { push @$e, "nome gia usato in $visti{$k}" } else { $visti{$k} = "$corto riga $s->{riga}" }
    $nst++; $cont++; $conT++ if $i->{t}; $con3++ if $i->{porte} >= 3;
    my $dett = sprintf('[%s | porte %s | calpestabili %d, M %d, T %d]', $s->{ruolo}, $s->{porte} // '?', $i->{calp}, $i->{m}, $i->{t});
    my $coda = @$a ? ' | AVVISO: ' . join('; AVVISO: ', @$a) : ''; $navv += scalar @$a; $nstavv++ if @$a;
    if (@$e) { $nerr++; $errF++; print "ERRORE  $corto:$s->{riga}  $s->{nome}  $dett | ", join('; ', @$e), "$coda\n"; if ($verboso) { print "        $_\n" for @{ $s->{righe} } } }
    else { $nok++; print "OK      $corto:$s->{riga}  $s->{nome}  $dett$coda\n" } }
  my @af; push @af, "il forziere T c e in $conT stanze su $cont (al massimo meta)" if $conT * 2 > $cont; push @af, 'nessuna stanza con 3 o 4 porte' if $cont && !$con3;
  $navv += scalar @af; printf "-- %s: %d stanze, %d con errori%s\n", $corto, $cont, $errF, @af ? ' | AVVISO sul file: ' . join('; AVVISO sul file: ', @af) : '';
}
printf "TOTALE: %d stanze, %d OK, %d ERRORE, %d avvisi in %d stanze%s\n", $nst, $nok, $nerr, $navv, $nstavv, $nint ? " ($nint intermezzi saltati)" : '';
exit($nerr ? 1 : 0);
