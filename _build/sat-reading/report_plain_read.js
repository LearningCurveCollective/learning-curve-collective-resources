/* SAT Reading series: the build adds this to a sheet that has a dollar sign in a text, a choice or a reason.
   The results report for a tutor (rkgReportHtml in the shared results kit) loads a math renderer, and that renderer
   reads everything between two dollar signs in one line as a formula. No sheet of this series has typeset math, so
   the report of such a sheet is written without the renderer and prints every amount as written. Its body is also
   marked for a math renderer to skip (MathJax 3 skips "mathjax_ignore", MathJax 2 skips "tex2jax_ignore"), in case
   the kit's renderer line changes and is no longer found here. */
(function(){
  if (typeof rkgReportHtml !== 'function' || rkgReportHtml.__plain) return;
  var rep0 = rkgReportHtml;
  rkgReportHtml = function(d){
    return rep0(d).replace(/<script>window\.MathJax = [^<]*<\/script>/, '')
                  .replace(/<script[^>]*\ssrc="[^"]*mathjax[^"]*"[^>]*><\/script>/i, '')
                  .replace('<body>', '<body class="mathjax_ignore tex2jax_ignore">');
  };
  rkgReportHtml.__plain = true;
})();
