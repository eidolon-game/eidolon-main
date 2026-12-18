#!/usr/bin/perl
# (25 nov) CATALOGO DELLE STANZE PRONTE: Brendon: "100 modelli di stanze di cripte di sale, e tra quelle incolli quelle sensate tra di loro".
# Le sezioni disegnate a mano restano in sezioni_<bioma>.txt; questo genera il resto del catalogo (fino a 100 aree per bioma) in catalogo_<bioma>.txt,
# UNA VOLTA SOLA e fuori dal gioco: il gioco incolla e basta. Ogni pianta: 20x20, porte nelle caselle 8-11 dei lati, bordo esterno di roccia, tutto raggiungibile.
# Uso: perl Tools/genera_sezioni.pl    (controlla e scrive Content_Raw/Dati/catalogo_*.txt)
use strict; use warnings; use utf8; binmode(STDOUT, ':utf8');
my $L = 20;
# per bioma: ostacoli veri, decori su cui si passa, nomi (luogo + dettaglio)
my %B = (
 cripte  => { ost => ["o","o","#"], dec => ["~","*","R",",",","], raro => ["C","A","T","B","S"], l => ['la navata','l ossario','la cripta','il chiostro','la sala','il sepolcreto','il refettorio','la cappella','il corridoio','la camera'], d => ['dei conti sbagliati','del sale grigio','dei nomi raschiati','delle urne vuote','del monaco seduto','delle campane murate','dei cento lumi','del pavimento crepato','delle dodici lapidi','della regola spezzata'] },
 bosco   => { ost => ["Y"], dec => ["f","f","r","w","g"], raro => ["n","T","R"], l => ['la radura','il boschetto','la conca','il sentiero','la macchia','il giardino','la gola','il nido','il colonnato','la forra'], d => ['delle radici in alto','dei funghi spenti','dei tronchi cavi','della pioggia che sale','dei nidi vuoti','delle felci alte','del cervo pietrificato','dei semi sputati','delle foglie rovesciate','del ramo spezzato'] },
 lago    => { ost => ["o","#"], dec => ["~","~","P","q"], raro => ["H","b","T","R"], l => ['la riva','il molo','la piazza','il canneto','la via','la darsena','il cortile','la pescheria','il guado','la secca'], d => ['sommersa a metà','delle campane affondate','delle reti marce','dei pontili storti','delle finestre allagate','dei pesci bianchi','della barca capovolta','dei gradini viscidi','del lume sott acqua','degli stivali spaiati'] },
 caldera => { ost => ["l","#"], dec => ["c","i","F","c"], raro => ["G","T","R","J"], l => ['la fornace','la balza','il crepaccio','la fucina','la terrazza','la scogliera','il passo','la cava','il camino','la conca'], d => ['della cenere bianca','dell ossidiana','del gelo che brucia','delle incudini fredde','del fumo fermo','della colata nera','delle ossa vetrificate','dei mantici','del ghiaccio caldo','della brace sepolta'] },
 mare    => { ost => ["N","O","#"], dec => ["~","x","a"], raro => ["k","T","R"], l => ['il fondale','il relitto','la barriera','la cala','la grotta','il banco','la stiva','il giardino','il canale','l ancoraggio'], d => ['dei coralli morti','delle conchiglie parlanti','dell ancora rossa','degli alberi maestri','delle perle cieche','dei remi spezzati','della marea ferma','dei capodogli','delle vele di pietra','del faro caduto'] },
 pietra  => { ost => ["Z","o","#"], dec => ["s","v","v"], raro => ["u","T","R"], l => ['la sala','il colonnato','il terrazzo','il chiostro','la via','il giardino','la balconata','la piazza','il corridoio','la galleria'], d => ['delle statue a metà','del respiro lento','delle mani tese','dei volti girati','del muschio grigio','dei pastori fermi','delle scale finte','dell eco grave','dei piedistalli vuoti','della parete calda'] },
 sole    => { ost => ["Q","o"], dec => ["h","y","h"], raro => ["X","e","T","R"], l => ['la meridiana','il cortile','la terrazza','il portico','la via','la piazza','il deserto','la scalinata','il santuario','la loggia'], d => ['delle ombre staccate','del mezzogiorno nero','degli specchi velati','delle lanterne spente','dei ciechi','della sabbia scura','delle sentinelle cotte','del sole murato','delle tende bruciate','dell ombra lunga'] },
 tempo   => { ost => ["o","#"], dec => ["t","z","c"], raro => ["I","p","T","R"], l => ['l orologeria','la sala','il corridoio','la stazione','l archivio','la bottega','il ponte','la camera','il cortile','la galleria'], d => ['delle ore perse','delle lancette','di ieri','della sabbia ferma','dei calendari','del pranzo interrotto','delle culle vuote','dei passi già fatti','del secondo ripetuto','delle date cancellate'] },
 ventre  => { ost => ["W","#"], dec => ["~","r","r"], raro => ["G","n","T"], l => ['la cavità','il condotto','la camera','la piega','la volta','il golfo','la valvola','il banchetto','la sacca','il corridoio'], d => ['delle costole','del fiele','della carne tesa','delle posate','del battito','dei commensali','della pelle sottile','del grasso freddo','delle ghiandole','del digiuno'] },
 bocca   => { ost => ["F","#"], dec => ["d","d","j"], raro => ["k","X","T","A"], l => ['la gengiva','il palato','l altare','la navata','il coro','la strettoia','la gola','il vestibolo','la cappella','la sala'], d => ['dei denti rotti','delle lacrime di pietra','dei giocattoli','del buio vivo','dei pellegrini','delle preghiere masticate','del respiro trattenuto','della lingua secca','dei nomi ingoiati','della fame'] },
);
my @FORME = qw(croce rotonda colonnato gemelle galleria cortile anfiteatro file pozzi serpentina terrazze isole clessidra stella abside pettine anello diagonale nave labirinto);
srand(20261125);
sub r { return int(rand($_[0])) } sub scelta { return $_[r(scalar @_)] }
for my $b (sort keys %B) {
  my $c = $B{$b}; my %visti; my @out; my $n = 0; my %nomi;
  for (my $t = 0; $t < 20000 && $n < 88; $t++) {
    my $forma = $FORME[$n % @FORME]; my @m = map { [ ('#') x $L ] } 1 .. $L;
    my ($cx, $cy) = (9.5, 9.5); my $p = 2 + r(3); my $fase = rand(6.28); my $ro = scelta(@{ $c->{ost} });
    for my $y (2 .. $L - 3) { for my $x (2 .. $L - 3) {
      my ($dx, $dy) = ($x - $cx, $y - $cy); my $d = sqrt($dx * $dx + $dy * $dy); my $ok = 0; my $a = atan2($dy, $dx);
      if ($forma eq 'croce') { $ok = abs($dx) < 3.2 + $p * 0.5 || abs($dy) < 3.2 + $p * 0.5 }
      elsif ($forma eq 'rotonda') { $ok = $d < 7.3 + sin($a * 3 + $fase) * 0.6; $ok = 0 if $d < 1.1 + $p * 0.5 && $p > 2 }
      elsif ($forma eq 'colonnato') { $ok = abs($dx) < 7.5 && abs($dy) < 7.5; $ok = 0 if ($x % (3 + $p % 2) == 2) && ($y % 4 == 1) && abs($dx) > 1.6 && abs($dy) > 1.6 }
      elsif ($forma eq 'gemelle') { $ok = (sqrt(($dx + 4) ** 2 + $dy ** 2) < 4.6) || (sqrt(($dx - 4) ** 2 + $dy ** 2) < 4.6) || (abs($dy) < 1.6 && abs($dx) < 5) || abs($dx) < 1.6 }
      elsif ($forma eq 'galleria') { $ok = abs($dy - sin($x * 0.5 + $fase) * 2) < 2.6 + $p * 0.3 || (abs($dx) < 1.8) || (abs($dy) < 1.6) }
      elsif ($forma eq 'cortile') { $ok = abs($dx) < 7.6 && abs($dy) < 7.6; $ok = 0 if abs(abs($dx) - 4) < 0.9 && abs(abs($dy) - 4) < 0.9; $ok = 0 if (abs(abs($dx) - 5.5) < 0.6 && abs($dy) > 2 && abs($dy) < 6) }
      elsif ($forma eq 'anfiteatro') { $ok = $d < 7.6; $ok = 0 if abs($d - 5.2) < 0.55 && (int(($a + 3.15) * 2.2 + $fase) % 3 == 0) && abs($dx) > 1.6 && abs($dy) > 1.6 }
      elsif ($forma eq 'file') { $ok = abs($dx) < 7.6 && abs($dy) < 7.6; $ok = 0 if ($y % 4 == $p % 4) && abs($dx) > 1.8 && abs($dx) < 6.4 && ($x % 5 != 0) }
      elsif ($forma eq 'pozzi') { $ok = abs($dx) < 7.6 && abs($dy) < 7.6; for my $q ([-4, -4], [4, -4], [-4, 4], [4, 4]) { $ok = 0 if sqrt(($dx - $q->[0]) ** 2 + ($dy - $q->[1]) ** 2) < 1.2 + $p * 0.25 } }
      elsif ($forma eq 'serpentina') { $ok = abs($dx - sin($y * 0.55 + $fase) * 3.6) < 2.5 || abs($dy - sin($x * 0.55) * 1.2) < 1.8 || abs($dx) < 1.4 }
      elsif ($forma eq 'terrazze') { $ok = abs($dx) + abs($dy) < 10.5; $ok = 0 if (abs(abs($dx) + abs($dy) - 7) < 0.5) && abs($dx) > 1.6 && abs($dy) > 1.6 }
      elsif ($forma eq 'isole') { $ok = abs($dx) < 7.6 && abs($dy) < 7.6; $ok = 0 if sin($x * 1.1 + $fase) * cos($y * 1.1 - $fase) > 0.62 && abs($dx) > 1.6 && abs($dy) > 1.6 }
      elsif ($forma eq 'clessidra') { $ok = abs($dx) < 2 + abs($dy) * 0.75 && abs($dy) < 7.6; $ok = 1 if abs($dy) < 1.6 && abs($dx) < 7.6 }
      elsif ($forma eq 'stella') { $ok = $d < 4.6 + 3 * abs(cos($a * 2)) }
      elsif ($forma eq 'abside') { $ok = (abs($dx) < 4.6 && abs($dy) < 7.6) || (sqrt($dx ** 2 + ($dy + 3) ** 2) < 6.4) || abs($dy) < 1.6; $ok = 0 if abs(abs($dx) - 3) < 0.6 && $y % 3 == 0 && $dy > 1.6 }
      elsif ($forma eq 'pettine') { $ok = abs($dy) < 2.4 || ($x % 5 < 3 && abs($dy) < 7.6) || abs($dx) < 1.6 }
      elsif ($forma eq 'anello') { $ok = $d > 3 + $p * 0.2 && $d < 7.6; $ok = 1 if (abs($dx) < 1.2 || abs($dy) < 1.2) && $d >= 3 }
      elsif ($forma eq 'diagonale') { $ok = abs($dx - $dy) < 3.4 || abs($dx) < 1.6 || abs($dy) < 1.6; $ok = 1 if abs($dx + $dy) < 1.8 + $p * 0.3 }
      elsif ($forma eq 'nave') { $ok = abs($dx) < 5.6 && abs($dy) < 7.6; $ok = 0 if abs(abs($dx) - 3) < 0.6 && ($y % 3 == 1); $ok = 1 if abs($dy) < 1.4 && abs($dx) < 7.6 }
      else { $ok = abs($dx) < 7.6 && abs($dy) < 7.6; $ok = 0 if ($x % 4 == 1 && $y % 4 != 3 && $y % 8 != $p) || ($y % 8 == 5 && $x % 4 != 3); $ok = 1 if abs($dx) < 1.4 || abs($dy) < 1.4 }
      $m[$y][$x] = '.' if $ok;
    } }
    # porte: almeno due, mai tutte uguali
    my @porte = ([1, 1, 1, 1], [1, 0, 1, 0], [1, 1, 1, 0], [0, 1, 1, 1], [1, 1, 0, 1], [1, 0, 1, 1], [0, 1, 0, 1], [1, 1, 0, 0]); my $P = $porte[ r(10) < 5 ? 0 : 1 + r(7) ];
    for my $k (9, 10) {   # la porta scava dal bordo verso il centro finche trova il vuoto
      if ($P->[0]) { for my $y (0 .. 9) { last if $y > 2 && $m[$y][$k] eq '.'; $m[$y][$k] = '.' } } if ($P->[2]) { for my $y (reverse 10 .. $L - 1) { last if $y < $L - 3 && $m[$y][$k] eq '.'; $m[$y][$k] = '.' } }
      if ($P->[3]) { for my $x (0 .. 9) { last if $x > 2 && $m[$k][$x] eq '.'; $m[$k][$x] = '.' } } if ($P->[1]) { for my $x (reverse 10 .. $L - 1) { last if $x < $L - 3 && $m[$k][$x] eq '.'; $m[$k][$x] = '.' } } }
    # raggiungibilita: si tiene solo la parte piu grande, e deve toccare tutte le porte
    my (@q, %v); my ($sx, $sy); CERCA: for my $y (6 .. 13) { for my $x (6 .. 13) { if ($m[$y][$x] eq '.') { ($sx, $sy) = ($x, $y); last CERCA } } } next unless defined $sx;
    @q = ([$sx, $sy]); $v{"$sx,$sy"} = 1;
    while (@q) { my ($x, $y) = @{ shift @q }; for my $d ([1, 0], [-1, 0], [0, 1], [0, -1]) { my ($u, $w) = ($x + $d->[0], $y + $d->[1]); next if $u < 0 || $w < 0 || $u >= $L || $w >= $L || $m[$w][$u] ne '.' || $v{"$u,$w"}++; push @q, [$u, $w] } }
    my $bene = 1; $bene = 0 if $P->[0] && !$v{"9,0"}; $bene = 0 if $P->[2] && !$v{"9,19"}; $bene = 0 if $P->[3] && !$v{"0,9"}; $bene = 0 if $P->[1] && !$v{"19,9"}; next unless $bene;
    my $tot = 0; for my $y (0 .. 19) { for my $x (0 .. 19) { if ($m[$y][$x] eq '.') { if ($v{"$x,$y"}) { $tot++ } else { $m[$y][$x] = '#' } } } } next if $tot < 85 || $tot > 250;
    # decori: a gruppi, lontano dalle porte; ostacoli decorativi solo dove non chiudono il passo (attorno tutto libero)
    my $lib = sub { my ($x, $y, $k) = @_; for my $yy ($y - $k .. $y + $k) { for my $xx ($x - $k .. $x + $k) { return 0 if $xx < 2 || $yy < 2 || $xx > 17 || $yy > 17 || $m[$yy][$xx] eq '#' } } return 1 };
    for (1 .. 2 + r(3)) { my $k = scelta(@{ $c->{dec} }); my ($x, $y) = (3 + r(14), 3 + r(14)); for (1 .. 4 + r(8)) { $m[$y][$x] = $k if $x > 2 && $y > 2 && $x < 17 && $y < 17 && $m[$y][$x] eq '.'; $x += r(3) - 1; $y += r(3) - 1; } }
    for (1 .. 60) { last if r(3) == 0; my ($x, $y) = (3 + r(14), 3 + r(14)); next unless $m[$y][$x] eq '.' && $lib->($x, $y, 1) && abs($x - 9.5) > 1 && abs($y - 9.5) > 1; $m[$y][$x] = $ro }
    for (1 .. 1 + r(3)) { my $k = scelta(@{ $c->{raro} }); for (1 .. 30) { my ($x, $y) = (3 + r(14), 3 + r(14)); if ($m[$y][$x] eq '.' && $lib->($x, $y, 1)) { $m[$y][$x] = $k; last } } }
    for (1 .. 1 + r(2)) { for (1 .. 30) { my ($x, $y) = (4 + r(12), 4 + r(12)); if ($m[$y][$x] eq '.' && $lib->($x, $y, 1)) { $m[$y][$x] = 'M'; last } } }
    my $testo = join("\n", map { join '', @$_ } @m); next if $visti{$testo}++;
    my $nome; for (1 .. 60) { $nome = scelta(@{ $c->{l} }) . ' ' . scelta(@{ $c->{d} }); last unless $nomi{$nome} } $nome .= ' (' . ($nomi{$nome} + 1) . ')' if $nomi{$nome}; $nomi{$nome}++;
    my @po; push @po, 'Nd' if $P->[0]; push @po, 'Ed' if $P->[1]; push @po, 'Sd' if $P->[2]; push @po, 'Od' if $P->[3];
    push @out, "\@sezione $nome | area | @po | pianta $forma\n$testo\n"; $n++;
  }
  open my $f, '>:utf8', "D:/LaGola/Content_Raw/Dati/catalogo_$b.txt" or die; print $f "# CATALOGO DELLE STANZE PRONTE ($b): generato da Tools/genera_sezioni.pl, il gioco le incolla e basta.\n\n", join("\n", @out); close $f;
  print "$b: $n stanze\n";
}
