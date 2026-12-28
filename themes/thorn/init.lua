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
vim.g.colors_name="aurora_thorn"
vim.api.nvim_set_hl(0,"Normal",{fg="#f1e8ff",bg="#0b0810"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#f1e8ff",bg="#21152f"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#21152f"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#c3bad1",bg="#0b0810"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#e35175",bg="#21152f"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#e35175",bg="#21152f"})
vim.api.nvim_set_hl(0,"Visual",{fg="#f1e8ff",bg="#44315c"})
vim.api.nvim_set_hl(0,"Comment",{fg="#c3bad1",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#e35175",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#c096fa",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#c096fa",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#d175ba",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#e35175",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#d175ba",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff607f",bg="#21152f"})
vim.api.nvim_set_hl(0,"Search",{fg="#0b0810",bg="#c096fa"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#f1e8ff",bg="#21152f"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#f1e8ff",bg="#44315c"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
