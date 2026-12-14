# Settings for Overleaf (and latexmk on any computer) when compiling a blog post.
# Every post in content/blog/<name>/main.tex uses the shared files in content/blog/
# (eddyblog.cls, macros.tex, refs.bib); this tells LaTeX and BibTeX to look there,
# whichever folder the compile runs from.
use Cwd;
my $blog = getcwd() . '/content/blog';
$ENV{'TEXINPUTS'} = "$blog//:" . ($ENV{'TEXINPUTS'} // '');
$ENV{'BIBINPUTS'} = "$blog//:" . ($ENV{'BIBINPUTS'} // '');
