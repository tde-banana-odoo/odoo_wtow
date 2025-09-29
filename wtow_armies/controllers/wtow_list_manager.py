from werkzeug.exceptions import BadRequest, NotFound, Unauthorized

from odoo.http import Controller, request, route
from odoo.tools import consteq


class WToWListManagerPortal(Controller):

    def _fetch_list(self, list_id, list_access_token):
        if not list_access_token:
            if request.env.user._is_public():
                raise BadRequest()
            if list_id and not request.env.user.has_group('mass_mailing.group_mass_mailing_user'):
                raise BadRequest()
        if list_id:
            list_su = request.env['wtow.army.list'].sudo().search(
                [('id', '=', list_id), ('create_uid', '=', request.env.uid)]
            )
            if not list_su:
                raise NotFound()
            if list_access_token and not consteq(list_su.access_token, list_access_token):
                raise Unauthorized()
        else:
            mailing_sudo = request.env['mailing.mailing'].sudo()
        return mailing_sudo

    @route(
        ['/wtow/list/<string:access_token>'],
        type='http', auth="public",
    )
    def wtow_army_list(self):
        print('youplaboum')
        values = self._prepare_portal_layout_values()
        values.update(self._prepare_home_portal_values([]))
        return request.render("portal.portal_my_home", values)
