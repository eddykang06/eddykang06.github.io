% eddyblog.cls: the format for blog posts on eddykang.com.
%
% The PDF that Overleaf shows is laid out like the web page: same text sizes,
% the same width of text column, bold numbered headings, and space between
% paragraphs instead of indents. Each post starts like this:
%
%   \documentclass{eddyblog}
%   \input{macros}
%   \title{How to make good latents for diffusion}
%   \date{2026-12-10}             % always YYYY-MM-DD
%   \blogimage{cover.png}         % optional: the picture in the blog list
%
% The website does not read this file. build.py turns each main.tex into a web
% page with Pandoc, and stylesheet.css gives the page the same look.

\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{eddyblog}[2026/12/14 Blog posts for eddykang.com]
\LoadClass{article}

% ---------- fonts ----------
% Text: TeX Gyre Heros, a free Helvetica. The site uses each device's system
% sans-serif font, which LaTeX can't load, so this is the closest match.
% Math stays in Computer Modern, which is what KaTeX draws on the site.
\RequirePackage[T1]{fontenc}
\RequirePackage{lmodern}  % scalable Computer Modern, for math at 11.55pt
\RequirePackage{tgheros}
\renewcommand{\familydefault}{\sfdefault}
\RequirePackage{amsmath, amssymb, amsthm, mathtools, bm}

% ---------- page ----------
% The site's text column is 784px wide (588pt). Body text is 15.4px (11.55pt).
\RequirePackage[paperwidth=684pt, paperheight=900pt, textwidth=588pt,
  top=54pt, bottom=60pt]{geometry}
\renewcommand{\normalsize}{%
  \fontsize{11.55pt}{15.5pt}\selectfont
  \abovedisplayskip 9pt plus 2pt minus 4pt
  \belowdisplayskip \abovedisplayskip
  \abovedisplayshortskip 3pt plus 2pt
  \belowdisplayshortskip 6pt plus 2pt minus 2pt}
\normalsize
\RequirePackage[skip=10pt plus 2pt]{parskip}

% ---------- headings ----------
% Sizes match the site: sections 19.8px, subsections 16.5px, sub-subsections
% 15.4px, all bold, numbered 1 / 1.1 / 1.1.1. Use \section* for an unnumbered one.
\RequirePackage{titlesec}
\setcounter{secnumdepth}{3}
\titleformat{\section}{\normalfont\fontsize{14.85pt}{18pt}\selectfont\bfseries}{\thesection}{0.8em}{}
\titleformat{\subsection}{\normalfont\fontsize{12.4pt}{15pt}\selectfont\bfseries}{\thesubsection}{0.8em}{}
\titleformat{\subsubsection}{\normalfont\normalsize\bfseries}{\thesubsubsection}{0.8em}{}
\titlespacing*{\section}{0pt}{21pt}{6pt}
\titlespacing*{\subsection}{0pt}{16.5pt}{4.5pt}
\titlespacing*{\subsubsection}{0pt}{13.5pt}{4.5pt}

% ---------- title and date ----------
% \date takes YYYY-MM-DD and prints it as the site does: "December 10, 2026".
\newcommand{\eb@month}[1]{\ifcase\number#1\or January\or February\or March\or April\or May\or June\or
  July\or August\or September\or October\or November\or December\fi}
\def\eb@printdate#1-#2-#3\relax{\eb@month{#2} \number#3, #1}
\newcommand{\eb@image}{}
\newcommand{\blogimage}[1]{\renewcommand{\eb@image}{#1}}
\renewcommand{\maketitle}{%
  {\noindent\fontsize{18.15pt}{22pt}\selectfont\bfseries\@title\par}
  \vspace{2pt}
  {\noindent\expandafter\eb@printdate\@date\relax\par}
  \vspace{4pt}}

% ---------- links, citations, figures ----------
\RequirePackage{xcolor}
\definecolor{ebaccent}{HTML}{1772D0}  % the site's link blue
\RequirePackage[colorlinks=true, linkcolor=ebaccent, urlcolor=ebaccent, citecolor=ebaccent]{hyperref}
% Numbered references, in the order they're first cited: \citep{key} gives [1],
% \citet{key} gives Ho et al. [1]. The website uses eddyblog.csl to print the same.
\RequirePackage[numbers, square, sort&compress]{natbib}
\bibliographystyle{unsrtnat}
\RequirePackage{graphicx, booktabs}
\RequirePackage[font=small, labelfont=bf]{caption}
\RequirePackage{listings}
\lstset{basicstyle=\ttfamily\small, columns=fullflexible, keepspaces=true, breaklines=true}
