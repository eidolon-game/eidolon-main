# (22 nov) Dai pezzi della mappa del Medieval Village (Saved/village_pezzi.txt) ricava le case: ogni tetto (Houses/Roofs) è il centro di una casa;
# a ogni casa vanno i pezzi del borgo (muri, travi, pali, porte, scuri, tetti, paglia, staccionate, lanterne, piccoli oggetti) entro il suo raggio.
# Scrive Content_Raw/Dati/case_village.txt:  @casa N  cx cy  pavimento  raggio   poi righe  mesh \t dx dy dz \t pitch yaw roll \t sx sy sz
use strict; use warnings;
my ($in, $out) = @ARGV;
open(my $f, '<', $in) or die "non apro $in";
my (@pezzi, @tetti);
while (<$f>) { chomp; my ($m, $l, $r, $s, $et) = split /\t/; next unless defined $et;
	next if $m =~ m{/(IcelandicTerrain|IcelandicVolcano|Rock|Boulder|Tree|Stump|Fallen|Roots|Embankment|Cliff|Grass|Fern|Plant|Bush|Moss|Branch|Pine|Fir|Beach|Granite|Lichen|Japanese)}i;
	next unless $m =~ m{/Game/(Meshes|Megascans/3D_Assets)/};
	my @L = split / /, $l; my @R = split / /, $r; my @S = split / /, $s;
	push @pezzi, [$m, @L, @R, @S, $et];
	if ($m =~ m{/Houses/Roofs/}) { push @tetti, [$L[0], $L[1], $L[2], $m]; } }
close $f;
# tetti vicini (< 6 m) = stessa casa
my @case;
for my $t (@tetti) { my $preso = 0; for my $c (@case) { if (($c->[0] - $t->[0])**2 + ($c->[1] - $t->[1])**2 < 600**2) { $preso = 1; last; } } push @case, [$t->[0], $t->[1], $t->[2]] unless $preso; }
open(my $o, '>', $out) or die "non scrivo $out";
print $o "# case del Medieval Village Megascans Sample (Quixel, licenza Fab gratuita): pezzi relativi al centro della casa, cm e gradi\n";
my $n = 0;
for my $c (@case) {
	my @mie;
	for my $p (@pezzi) { my ($dx, $dy) = ($p->[1] - $c->[0], $p->[2] - $c->[1]); next if $dx * $dx + $dy * $dy > 820**2;
		# ogni pezzo va alla casa più vicina
		my $best = 1e18; my $bc; for my $k (@case) { my $d = ($p->[1] - $k->[0])**2 + ($p->[2] - $k->[1])**2; if ($d < $best) { $best = $d; $bc = $k; } } next unless $bc == $c;
		push @mie, $p; }
	next if @mie < 15;
	# pavimento: la quota più bassa tra pali, muri, porte e basamenti (o il 5% più basso di tutti i pezzi)
	my @zs = sort { $a <=> $b } map { $_->[3] } grep { $_->[0] =~ /(Wall|Post|Pole|Door|Skirt|Porch|Base|Plank)/i } @mie;
	@zs = sort { $a <=> $b } map { $_->[3] } @mie unless @zs;
	my $pav = $zs[int(@zs * 0.05)];
	my $rmax = 0; for my $p (@mie) { my $d = sqrt(($p->[1] - $c->[0])**2 + ($p->[2] - $c->[1])**2); $rmax = $d if $d > $rmax && $p->[0] !~ /Thatch/i; }
	$n++;
	printf $o "\@casa %d\t%.0f %.0f\t%.0f\t%.0f\t%d\n", $n, $c->[0], $c->[1], $pav, $rmax, scalar(@mie);
	for my $p (@mie) { printf $o "%s\t%.1f %.1f %.1f\t%.2f %.2f %.2f\t%.3f %.3f %.3f\n", $p->[0], $p->[1] - $c->[0], $p->[2] - $c->[1], $p->[3] - $pav, $p->[4], $p->[5], $p->[6], $p->[7], $p->[8], $p->[9]; }
}
close $o; print "case: $n (tetti $#tetti+1), pezzi utili ", scalar(@pezzi), "\n";
