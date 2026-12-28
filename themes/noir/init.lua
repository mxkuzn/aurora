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
vim.g.colors_name="aurora_noir"
vim.api.nvim_set_hl(0,"Normal",{fg="#dadbdd",bg="#090a0b"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#dadbdd",bg="#242629"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#242629"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#b2b3b5",bg="#090a0b"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#a3a7ac",bg="#242629"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#a3a7ac",bg="#242629"})
vim.api.nvim_set_hl(0,"Visual",{fg="#dadbdd",bg="#525455"})
vim.api.nvim_set_hl(0,"Comment",{fg="#b2b3b5",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#a3a7ac",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#f7f7f2",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#f7f7f2",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#cfd1d0",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#a3a7ac",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#cfd1d0",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#e3e3e4",bg="#242629"})
vim.api.nvim_set_hl(0,"Search",{fg="#090a0b",bg="#f7f7f2"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#dadbdd",bg="#242629"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#dadbdd",bg="#525455"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
