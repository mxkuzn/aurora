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
vim.g.colors_name="aurora_octane"
vim.api.nvim_set_hl(0,"Normal",{fg="#f4f1ea",bg="#0d0e11"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#f4f1ea",bg="#25262a"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#25262a"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#c6c4c0",bg="#0d0e11"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#ffab42",bg="#25262a"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#ffab42",bg="#25262a"})
vim.api.nvim_set_hl(0,"Visual",{fg="#f4f1ea",bg="#552e2e"})
vim.api.nvim_set_hl(0,"Comment",{fg="#c6c4c0",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#ffab42",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#ff493d",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#ff493d",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#ff783f",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#ffab42",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#ff783f",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff5449",bg="#25262a"})
vim.api.nvim_set_hl(0,"Search",{fg="#0d0e11",bg="#ff493d"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#f4f1ea",bg="#25262a"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#f4f1ea",bg="#552e2e"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
