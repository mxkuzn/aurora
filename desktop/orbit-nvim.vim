" Aurora Orbit · only for empty interactive sessions, no keyboard mappings.
if !exists('g:aurora_orbit_loaded')
 let g:aurora_orbit_loaded=1
 let g:netrw_banner=0
 let g:netrw_liststyle=3
 let g:netrw_winsize=28
 command! AuroraTree Lexplore
 function! AuroraHome() abort
  if argc() || !empty(expand('%')) || &modified || &buftype !=# '' || line('$')!=1 || getline(1)!=# '' || empty(nvim_list_uis()) || &columns < 72 || &lines < 23 | return | endif
  let l:t=trim(readfile(expand('~/.local/share/aurora-local/current'))[0])
  let l:f=expand('~/.config/fastfetch/').l:t.'.txt'
  if !filereadable(l:f) | return | endif
  let l:logo=map(readfile(l:f), 'substitute(v:val,"^[$][0-9]","","")')
  let l:rows=['','']+l:logo+['','  ────────────────────────────','','  :AuroraTree    Project tree','  :e file        Open file','  :browse oldfiles   Recent files','  :enew          New buffer','  :q             Quit']
  setlocal buftype=nofile bufhidden=wipe nobuflisted noswapfile nonumber norelativenumber nocursorline signcolumn=no
  call setline(1,map(l:rows,'repeat(" ",max([0,(&columns-strdisplaywidth(v:val))/2])).v:val'))
  setlocal nomodified
  call matchadd('Title','\%<13l.*')
 endfunction
 augroup AuroraStart
  autocmd!
  autocmd VimEnter * call AuroraHome()
 augroup END
endif
