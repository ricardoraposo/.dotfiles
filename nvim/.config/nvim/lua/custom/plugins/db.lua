local function load_local_dadbod_config()
  local local_config = vim.fn.stdpath('data') .. '/dadbod-local.lua'
  if vim.uv.fs_stat(local_config) then
    dofile(local_config)
  end
end

return {
  'kristijanhusak/vim-dadbod-ui',
  dependencies = {
    { 'tpope/vim-dadbod', lazy = true, cmd = { 'DB' }, config = load_local_dadbod_config },
    { 'kristijanhusak/vim-dadbod-completion', ft = { 'sql', 'mysql', 'plsql' }, lazy = true },
  },
  cmd = {
    'DBUI',
    'DBUIToggle',
    'DBUIAddConnection',
    'DBUIFindBuffer',
  },
  init = function()
    vim.g.db_ui_use_nerd_fonts = 1
  end,
}
