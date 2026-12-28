vim.opt.termguicolors=true
vim.opt.number=true
vim.opt.cursorline=true
vim.opt.signcolumn="yes"
vim.opt.ignorecase=true
vim.opt.smartcase=true
vim.opt.expandtab=true
vim.opt.shiftwidth=4
vim.opt.tabstop=4
vim.cmd("syntax enable")
vim.cmd("filetype plugin indent on")
vim.g.colors_name="aurora_sirocco"
vim.api.nvim_set_hl(0,"Normal",{fg="#f7edef",bg="#150d11"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#f7edef",bg="#331a1c"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#331a1c"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#ccbfc1",bg="#150d11"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#ffb337",bg="#331a1c"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#ffb337",bg="#331a1c"})
vim.api.nvim_set_hl(0,"Visual",{fg="#f7edef",bg="#603026"})
vim.api.nvim_set_hl(0,"Comment",{fg="#ccbfc1",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#ffb337",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#ff804a",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#ff804a",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#ff9841",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#ffb337",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#ff9841",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff6b5d",bg="#331a1c"})
vim.api.nvim_set_hl(0,"Search",{fg="#150d11",bg="#ff804a"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#f7edef",bg="#331a1c"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#f7edef",bg="#603026"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
