# O latexmk lê o rc do diretório em que é chamado, antes do -cd: da raiz
# (latexmk -cd latex/tcc.tex), vale o mesmo de latex/latexmkrc.
do './latex/latexmkrc' or die "latexmkrc: latex/latexmkrc: " . ($@ || $!) . "\n";
