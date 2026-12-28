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
vim.g.colors_name="aurora_hadal"
vim.api.nvim_set_hl(0,"Normal",{fg="#d7f7fa",bg="#040e18"})
vim.api.nvim_set_hl(0,"NormalFloat",{fg="#d7f7fa",bg="#0a2839"})
vim.api.nvim_set_hl(0,"CursorLine",{fg="NONE",bg="#0a2839"})
vim.api.nvim_set_hl(0,"LineNr",{fg="#aac9d0",bg="#040e18"})
vim.api.nvim_set_hl(0,"CursorLineNr",{fg="#609bff",bg="#0a2839"})
vim.api.nvim_set_hl(0,"StatusLine",{fg="#609bff",bg="#0a2839"})
vim.api.nvim_set_hl(0,"Visual",{fg="#d7f7fa",bg="#15525d"})
vim.api.nvim_set_hl(0,"Comment",{fg="#aac9d0",bg="NONE"})
vim.api.nvim_set_hl(0,"Function",{fg="#609bff",bg="NONE"})
vim.api.nvim_set_hl(0,"Keyword",{fg="#3ce7db",bg="NONE"})
vim.api.nvim_set_hl(0,"Statement",{fg="#3ce7db",bg="NONE"})
vim.api.nvim_set_hl(0,"String",{fg="#4dc3ec",bg="NONE"})
vim.api.nvim_set_hl(0,"Type",{fg="#609bff",bg="NONE"})
vim.api.nvim_set_hl(0,"Constant",{fg="#4dc3ec",bg="NONE"})
vim.api.nvim_set_hl(0,"Error",{fg="#ff778e",bg="#0a2839"})
vim.api.nvim_set_hl(0,"Search",{fg="#040e18",bg="#3ce7db"})
vim.api.nvim_set_hl(0,"Pmenu",{fg="#d7f7fa",bg="#0a2839"})
vim.api.nvim_set_hl(0,"PmenuSel",{fg="#d7f7fa",bg="#15525d"})

vim.cmd("source ~/.local/share/aurora-local/orbit-nvim.vim")
