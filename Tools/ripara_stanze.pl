#!/usr/bin/perl
# ATTENZIONE: SOLO per i cataloghi generati (catalogo_*.txt). Sulle sezioni a mano mura anche i grossi arredi voluti (colonna di sale, albero che cammina, funghi sul vuoto).
# (26 nov) RIPARA LE STANZE con caselle irraggiungibili (complemento di Tools/valida_stanze.pl).
# Uso: perl Tools/ripara_stanze.pl <file> [<file>...]   (riscrive il file, copia del vecchio in <file>.bak)
# Per ogni stanza: parte dai varchi sul bordo e visita il pavimento (gli arredi e la roccia bloccano).
#  1. se resta pavimento staccato, toglie l'arredo o il masso 'o' che separa la parte raggiunta da quella staccata (diventa '.'), e ripete;
#  2. un arredo con collisione che ha pavimento libero solo da un lato in un passaggio largo una casella diventa '.';
#  3. il pavimento ancora staccato diventa roccia '#'.
# Tocca solo le stanze che hanno qualcosa da riparare e scrive cosa ha cambiato.
use strict; use warnings; use utf8;
binmode(STDOUT, ':utf8');
my $L = 20;
my %PIENO = map { $_ => 1 } split //, '#oVlNOZuXQIW';
my %OST = map { $_ => 1 } split //, 'TBLASC*Y';
sub blocca { my $c = shift; return $PIENO{$c} || $OST{$c} }

for my $file (@ARGV) {
  open my $f, '<:utf8', $file or die "$file: $!"; my @righe = <$f>; close $f;
  my $cambiate = 0;
  for (my $i = 0; $i < @righe; $i++) {
    next unless $righe[$i] =~ /^\@sezione\s+([^|]+)/; my $nome = $1; $nome =~ s/\s+$//;
    my @g; for my $k (1 .. $L) { my $r = $righe[$i + $k] // ''; $r =~ s/[\r\n]+$//; last if length($r) != $L || $r =~ / /; push @g, [ split //, $r ] }
    next unless @g == $L;
    my @log;
    my $visita = sub {
      my %v; my @q;
      # si parte dalla casella libera piu vicina al centro (cosi anche una porta staccata dal resto conta come staccata)
      my ($bx, $by, $bd) = (-1, -1, 1e9); for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { next if blocca($g[$y][$x]); my $d = ($x - 9.5) ** 2 + ($y - 9.5) ** 2; ($bx, $by, $bd) = ($x, $y, $d) if $d < $bd } }
      if ($bx >= 0) { $v{"$bx,$by"} = 1; push @q, [$bx, $by] }
      while (@q) { my ($x, $y) = @{ shift @q }; for my $d ([1,0],[-1,0],[0,1],[0,-1]) { my ($u, $w) = ($x + $d->[0], $y + $d->[1]); next if $u < 0 || $w < 0 || $u >= $L || $w >= $L || blocca($g[$w][$u]) || $v{"$u,$w"}++; push @q, [$u, $w] } }
      return \%v };
    for my $giro (1 .. 30) {
      my $v = $visita->(); my $tolto = 0;
      CELLA: for my $y (1 .. $L - 2) { for my $x (1 .. $L - 2) { my $c = $g[$y][$x]; next unless $OST{$c} || $c eq 'o';
        my ($dentro, $fuori) = (0, 0);
        for my $d ([1,0],[-1,0],[0,1],[0,-1]) { my ($u, $w) = ($x + $d->[0], $y + $d->[1]); my $n = $g[$w][$u]; next if blocca($n); if ($v->{"$u,$w"}) { $dentro = 1 } else { $fuori = 1 } }
        if ($dentro && $fuori) { $g[$y][$x] = '.'; push @log, "tolto '$c' in ($x,$y)"; $tolto = 1; last CELLA } } }
      last unless $tolto }
    # arredo nel mezzo di un passaggio largo una casella (roccia ai due lati opposti): lo si toglie
    for my $y (1 .. $L - 2) { for my $x (1 .. $L - 2) { my $c = $g[$y][$x]; next unless $OST{$c};
      my $oriz = $PIENO{$g[$y-1][$x]} && $PIENO{$g[$y+1][$x]} && !blocca($g[$y][$x-1]) && !blocca($g[$y][$x+1]);
      my $vert = $PIENO{$g[$y][$x-1]} && $PIENO{$g[$y][$x+1]} && !blocca($g[$y-1][$x]) && !blocca($g[$y+1][$x]);
      if ($oriz || $vert) { $g[$y][$x] = '.'; push @log, "tolto '$c' in ($x,$y) (tappava un passaggio)" } } }
    my $v = $visita->();
    for my $y (0 .. $L - 1) { for my $x (0 .. $L - 1) { my $c = $g[$y][$x]; next if $PIENO{$c} || $v->{"$x,$y"}; next if $OST{$c} && grep { my ($u, $w) = ($x + $_->[0], $y + $_->[1]); $u >= 0 && $w >= 0 && $u < $L && $w < $L && $v->{"$u,$w"} } ([1,0],[-1,0],[0,1],[0,-1]);
      $g[$y][$x] = '#'; push @log, "murato '$c' in ($x,$y)" } }
    next unless @log;
    for my $k (1 .. $L) { $righe[$i + $k] = join('', @{ $g[$k - 1] }) . "\n" }
    $cambiate++; print "$file: $nome -> ", join('; ', @log), "\n";
  }
  if ($cambiate) { rename $file, "$file.bak"; open my $o, '>:utf8', $file or die; print $o @righe; close $o }
  print "$file: $cambiate stanze riparate\n";
}
