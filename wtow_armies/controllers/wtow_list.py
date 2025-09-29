from werkzeug.exceptions import BadRequest, NotFound, Unauthorized

from odoo.http import Controller, request, route
from odoo.tools import consteq


class WToWListPortal(Controller):

    @route(['/wtow/my'], type='http', auth="user")
    def wtow_army_list(self):
        my_lists = request.env['wtow.list'].search(self._wtow_army_list_domain())
        return request.render(
            "wtow_armies.wtow_my",
            self._army_list_prepare_values(my_lists),
        )

    def _wtow_army_list_domain(self):
        return [
            '|',
            ('owner_id', '=', request.env.uid),
            ('favorite_ids', 'in', request.env.uid),
        ]

    def _army_list_prepare_values(self, my_lists):
        return {
            'my_lists': my_lists,
        }
