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
vim.g.colors_name="aurora_pulsar"
vim.api.nvim_set_hl(0,"Normal",{fg="#e9eaff",bg="#090d20"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#e9eaff",bg="#1b2147"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#1b2147"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#c6c8e7",bg="#090d20"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#8ecaff",bg="#1b2147"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#8ecaff",bg="#1b2147"})
vim.api.nvim_set_hl(0,"Visual",{fg="#e9eaff",bg="#482451"})
vim.api.nvim_set_hl(0,"Comment",{fg="#c6c8e7",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#8ecaff",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#ff709b",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#ff709b",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#cbf67d",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#8ecaff",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#cbf67d",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff6775",bg="#1b2147"})
vim.api.nvim_set_hl(0,"Search",{fg="#090d20",bg="#ff709b"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#e9eaff",bg="#1b2147"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#e9eaff",bg="#482451"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
