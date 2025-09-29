import { X2ManyField, x2ManyField } from "@web/views/fields/x2many/x2many_field";
import { useX2ManyCrud, useOpenX2ManyRecord } from "@web/views/fields/relational_utils";
import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";
import { user } from "@web/core/user";
import { useService } from '@web/core/utils/hooks';
import { ListRenderer } from "@web/views/list/list_renderer";
import { onWillStart } from "@odoo/owl";


export class EntriesListRenderer extends ListRenderer {
    static rowsTemplate = "wtow_armies.EntriesListRenderer.Rows";
    static template = "wtow_armies.EntriesListRenderer";

    setup() {
        super.setup();
        this.orm = useService('orm');
        this.actionService = useService("action");

        onWillStart(async () => {
            const slotsLst = await this.orm.searchRead('wtow.unit.slot', []);

            [this.user] = await this.orm.read("res.users", [user.userId], ["name"]);
            this.isAdmin = await user.hasGroup("base.group_erp_manager");

            this.warningJson = this.env.model.root.data.warning_json;
            this.slotsInfoJson = this.env.model.root.data.slots_info_json;
        });
    }

    get colspan() {
        const span = this.allColumns.length;
        if (this.isEditable) {
            return span + 1;
        }

        return span;
    }

    get groupBy() {
        return 'unit_slot_id';
    }

    get groupedList() {
        const grouped = {};

        for (const [slotId, slotInfo] of Object.entries(this.slotsInfoJson)) {
            grouped[slotInfo.slot_name] = {
                id: parseInt(slotId),
                costMax: slotInfo.cost_max,
                costMin: slotInfo.cost_min,
                currentCost: slotInfo.current_cost,
                name: slotInfo.slot_name || _t('Other'),
                list: {
                    records: [],
                },
            }
        }

        for (const record of this.list.records) {
            const data = record.data;
            const group = data[this.groupBy];
            const groupId = parseInt(group.id);
            const slotInfo = this.slotsInfoJson[groupId];
            const slotName = slotInfo.slot_name;

            grouped[slotName].list.records.push(record);
        }
        return grouped;
    }

    get hasContent() {
        return this.props.list.records.length;
    }

    get isEditable() {
        return this.props.editable !== false;
    }

    async onCellClicked(record, column, ev) {
        if (!this.isEditable) {
            return;
        }

        return await super.onCellClicked(record, column, ev);
    }

    async skillTypesAction() {
        return this.actionService.doAction("hr_skills.hr_skill_type_action");
    }

    async openSkillsReport() {
        // fetch id through employee or public.employee
        const id = this.env.model.root.data.id || this.env.model.root.data.employee_id.id;
        this.actionService.doAction({
            type: "ir.actions.act_window",
            name: _t("Skills Report"),
            res_model: "hr.employee.skill.history.report",
            view_mode: "graph,list",
            views: [[false, "graph"]],
            context: {
                'fill_temporal': false,
            },
            target: "current",
            domain: [['employee_id', '=', id]],
        });
    }

    get showTimeline() {
        return this.SkillsRight && !this.props.list.context.no_timeline;
    }

    get SkillsRight() {
        return this.isAdmin;
    }
}


export class EntriesX2ManyField extends X2ManyField {
    static components = {
        ...X2ManyField.components,
        ListRenderer: EntriesListRenderer,
    };
    setup() {
        super.setup();
        this.orm = useService('orm');
        this.actionService = useService('action');

        const { saveRecord, updateRecord } = useX2ManyCrud(
            () => this.list,
            this.isMany2Many
        );

        const openRecord = useOpenX2ManyRecord({
            resModel: this.list.resModel,
            activeField: this.activeField,
            activeActions: this.activeActions,
            getList: () => this.list,
            saveRecord: saveRecord,
            updateRecord: updateRecord,
            withParentId: this.props.widget !== "many2many",
        });

        this._openRecord = (params) => {
            params.title = this.getWizardTitleName();
            openRecord({...params});
        };
    }

    getWizardTitleName() {
        return _t("Unit")
    }

    async onAdd({ context, editable } = {}) {
        return super.onAdd({
            editable,
            context: {
                ...context,
            }
        });
    }
}

export const entries2ManyField = {
    ...x2ManyField,
    component: EntriesX2ManyField,
};

registry.category("fields").add("entries_one2many", entries2ManyField);
