# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
# latexdiff-ao-vivo.latexmkrc — o rc que o bin/latexdiff-ao-vivo.sh passa
# ao latexmk (-r), depois do texto/latex/latexmkrc: copia o PDF de cada
# passada do LuaLaTeX que termina sem erro para AO_VIVO_PDF, o PDF que o
# Evince mostra, com o .synctex.gz ao lado.
#
# Quando o .aux pede uma segunda passada, o PDF da primeira chega ao
# Evince uns 16 s antes do final, com o texto novo; até a segunda, um
# número de página, de referência ou do sumário pode estar velho
# (docs/processo/tempo-da-compilacao.md). Uma segunda chamada do latexmk
# com $max_repeat = 1 na primeira não serve: no ensaio, a primeira parou
# sem os arquivos estáveis, e o .fdb_latexmk que ela deixou levou a
# segunda a responder "Nothing to do".
#
# A passada sem erro é a que escreve "Output written on" no .log e não
# tem linha de erro do TeX ("! "): com -halt-on-error, a que para deixa o
# PDF da passada anterior no Evince. O .synctex.gz vai antes do PDF,
# porque o Evince o relê quando o PDF muda, e sem ele o PDF da passada
# não vai, para o SyncTeX não usar o .synctex.gz de outro PDF; o PDF vai
# por um .tmp renomeado, para o Evince não ler um PDF pela metade.
use File::Copy qw(copy);
add_hook('after_xlatex_analysis', sub {
  my %info = @_;
  my $destino = $ENV{AO_VIVO_PDF} // '';
  my ($pdf, $log) = ($info{dest} // '', $info{log_file} // '');
  return 0 unless length $destino && $pdf =~ /\.pdf$/ && -f $pdf && open(my $l, '<:raw', $log);
  my ($escreveu, $erro) = (0, 0);
  while (<$l>) {
    $escreveu = 1 if /^Output written on /;
    $erro = 1 if /^! /;
  }
  close $l;
  return 0 unless $escreveu && !$erro;
  (my $synctex = $pdf) =~ s/\.pdf$/.synctex.gz/;
  (my $synctex_destino = $destino) =~ s/\.pdf$/.synctex.gz/;
  unless (-f $synctex && copy($synctex, $synctex_destino)) {
    warn "latexdiff-ao-vivo.latexmkrc: não copiei $synctex, nem o PDF da passada\n";
    return 0;
  }
  if (copy($pdf, "$destino.tmp") && rename("$destino.tmp", $destino)) {
    print "latexdiff-ao-vivo.latexmkrc: PDF da passada copiado para $destino\n";
  } else {
    warn "latexdiff-ao-vivo.latexmkrc: não copiei $pdf para $destino: $!\n";
  }
  return 0;
});
1;
