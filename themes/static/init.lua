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
vim.g.colors_name="aurora_static"
vim.api.nvim_set_hl(0,"Normal",{fg="#f8edff",bg="#0c0810"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#f8edff",bg="#21132d"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#21132d"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#cbb7d9",bg="#0c0810"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#f3c370",bg="#21132d"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#f3c370",bg="#21132d"})
vim.api.nvim_set_hl(0,"Visual",{fg="#f8edff",bg="#472261"})
vim.api.nvim_set_hl(0,"Comment",{fg="#cbb7d9",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#f3c370",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#ce9aff",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#ce9aff",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#f094b4",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#f3c370",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#f094b4",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff6476",bg="#21132d"})
vim.api.nvim_set_hl(0,"Search",{fg="#230c35",bg="#ce9aff"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#f8edff",bg="#21132d"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#f8edff",bg="#472261"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
