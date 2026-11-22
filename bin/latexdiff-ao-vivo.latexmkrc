# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
# latexdiff-ao-vivo.latexmkrc — o rc que o bin/latexdiff-ao-vivo.sh passa
# ao latexmk (-r), depois do texto/latex/latexmkrc: copia o PDF de cada
# passada do LuaLaTeX que termina sem erro para AO_VIVO_PDF, o PDF que o
# Evince mostra, com o .synctex.gz ao lado, salvo a passada em que o vão
# de um par lado a lado é menor que o que a listagem do filtro na (b)
# pede (abaixo).
#
# Quando o .aux pede uma segunda passada, o PDF da primeira chega ao
# Evince uns 16 s antes do final, com o texto novo, salvo quando a
# primeira tem o vão menor; até a segunda, um
# número de página, de referência ou do sumário pode estar velho
# (docs/processo/tempo-da-compilacao.md). Uma segunda chamada do latexmk
# com $max_repeat = 1 na primeira não serve: no ensaio, a primeira parou
# sem os arquivos estáveis, e o .fdb_latexmk que ela deixou levou a
# segunda a responder "Nothing to do".
#
# A passada sem erro é a que escreve "Output written on" no .log e não
# tem linha de erro do TeX ("! "): com -halt-on-error, a que para deixa o
# PDF da passada anterior no Evince. A passada em que o vão de um par
# lado a lado é menor que o que a listagem do filtro na coluna (b) pede
# (o par sem a marca do vão largo no .aux, ou com a de outra
# compilação), que o texto/latex/src_code.sty avisa no .log ("vao largo
# na passada seguinte"), também não vai: nela, os números da (b) têm
# menos vão do que pedem, e a passada seguinte, que o .aux mudado pede,
# lê a marca nova do vão largo. O
# .synctex.gz vai antes do PDF, porque o Evince o relê quando o PDF
# muda, e sem ele o PDF da passada
# não vai, para o SyncTeX não usar o .synctex.gz de outro PDF; o PDF vai
# por um .tmp renomeado, para o Evince não ler um PDF pela metade.
#
# Com AO_VIVO_LINHA, o primeiro PDF copiado leva o Evince a essa linha do
# .tex (AO_VIVO_SALTO, o bin/evince-na-linha.sh, 1,5 s depois, em segundo
# plano, para a recarga vir antes e o latexmk não esperar), e o arquivo
# AO_VIVO_SALTOU marca que o gancho já pediu o salto: o
# bin/latexdiff-ao-vivo.sh só salta ele mesmo sem a marca, como na
# compilação sem passada nenhuma. O salto atrasado só sai se a marca ainda existe: a
# compilação que falha a apaga antes de devolver ao Evince o PDF de antes,
# em que a linha não é a da edição.
use File::Copy qw(copy);
add_hook('after_xlatex_analysis', sub {
  my %info = @_;
  my $destino = $ENV{AO_VIVO_PDF} // '';
  my ($pdf, $log) = ($info{dest} // '', $info{log_file} // '');
  return 0 unless length $destino && $pdf =~ /\.pdf$/ && -f $pdf && open(my $l, '<:raw', $log);
  my ($escreveu, $erro) = (0, 0);
  while (<$l>) {
    $escreveu = 1 if /^Output written on /;
    $erro = 1 if /^! / || /^Package src_code Warning: vao largo na passada seguinte/;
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
    my ($linha, $salto, $saltou) =
      map { $ENV{$_} // '' } qw(AO_VIVO_LINHA AO_VIVO_SALTO AO_VIVO_SALTOU);
    if (length $linha && length $salto && length $saltou && !-e $saltou
        && open(my $marca, '>', $saltou)) {
      close $marca;
      system('sh', '-c',
             '(sleep 1.5; [ -e "$3" ] && exec "$0" --se-aberto "$1" "$2") >/dev/null 2>&1 &',
             $salto, $destino, $linha, $saltou);
    }
  } else {
    warn "latexdiff-ao-vivo.latexmkrc: não copiei $pdf para $destino: $!\n";
  }
  return 0;
});
1;
