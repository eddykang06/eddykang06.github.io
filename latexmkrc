# Settings for Overleaf (and latexmk on any computer) when compiling a blog post.
# Every post in content/blog/<name>/main.tex uses the shared files in content/blog/
# (eddyblog.cls, macros.tex, refs.bib). This adds that folder to where LaTeX and
# BibTeX look, after the post's own folder (".") so each post finds its own main.tex.
use Cwd;
my $blog = getcwd() . '/content/blog';
$ENV{'TEXINPUTS'} = ".:$blog:" . ($ENV{'TEXINPUTS'} // '');
$ENV{'BIBINPUTS'} = ".:$blog:" . ($ENV{'BIBINPUTS'} // '');
